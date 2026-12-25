"""run_faithfulness.py -- 第 6 张卡：接真 llm_complete 跑通忠实度全链路。

两件事：
  1) 1 条真样本：DECOMPOSE 拆论断 -> 逐条 JUDGE 判支持 -> 忠实度，附完整调用明细。
  2) 60 条全拒答假输出对照：复现「错误实现空 claims 返回 1.0」的刷分陷阱，
     与正确实现（faithfulness.py 返回 0.0）逐条对比。

用法：
  .venv/bin/python run_faithfulness.py --mode real   # 真 deepseek-ai/DeepSeek-V3
  .venv/bin/python run_faithfulness.py --mode dry    # 确定性假 LLM，无网络验收管道

产物：
  faithfulness_probe.json    逐条明细 + 调用 stats
  忠实度真机验证报告.md       可读报告
"""
import argparse
import json
from pathlib import Path
from types import SimpleNamespace

from faithfulness import faithfulness
from judge_pipe import make_decompose_fn, make_judge_fn

HERE = Path(__file__).resolve().parent
GOLDEN = HERE / "golden_set.jsonl"

# 第 5 张卡定稿样本：2 条事实，1 条支持、1 条数字对不上
SAMPLE_CONTEXT = "[1] 测试精准度判定的阈值设定为 0.8。[2] 本次评测共 30 条样本。"
SAMPLE_ANSWER = "测试精准度判定的阈值是 0.8[1]，测试数据一共有 12 条[2]。"
SAMPLE_CLAIMS = [
    "测试精准度判定的阈值是 0.8[1]",
    "测试数据一共有 12 条[2]",
]
REFUSAL_ANSWER = "资料不足，无法回答。"


def dry_llm(messages, temperature=0):
    """确定性假 LLM：用于无 key 时验收整条管道，行为与第 5 张卡验收 1 一致。"""
    assert temperature == 0
    user = messages[-1]["content"]
    if user.startswith("<answer> = "):
        answer = user[len("<answer> = "):]
        if answer == REFUSAL_ANSWER:
            raw = '{"claims": []}'
        else:
            raw = json.dumps({"claims": SAMPLE_CLAIMS}, ensure_ascii=False)
        return SimpleNamespace(content=raw, usage=None, model="dry/DeepSeek-V3", latency_ms=0.0)
    if '<claim> = 测试精准度判定的阈值是 0.8[1]' in user:
        return SimpleNamespace(content='{"supported": true}', usage=None,
                               model="dry/DeepSeek-V3", latency_ms=0.0)
    return SimpleNamespace(content='{"supported": false}', usage=None,
                           model="dry/DeepSeek-V3", latency_ms=0.0)


def wrong_faithfulness(answer: str, context: str, decompose_fn, judge_fn) -> float:
    """反面教材：教程里「顺手」写成 claims 为空返回 1.0 的刷分版本。"""
    claims = decompose_fn(answer)["claims"]
    if not claims:
        return 1.0
    return sum(1 for c in claims if judge_fn(context, c)["supported"]) / len(claims)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["real", "dry"], default="real")
    args = ap.parse_args()

    if args.mode == "real":
        from llm_client import CALL_LOG, llm_complete, DEFAULT_MODEL
        llm = llm_complete
        model_name = DEFAULT_MODEL
    else:
        CALL_LOG = []
        llm = dry_llm
        model_name = "dry/DeepSeek-V3"

    stats: dict = {}
    decompose_fn = make_decompose_fn(llm, stats=stats)
    judge_fn = make_judge_fn(llm, stats=stats)

    # ---- 任务 1：1 条真样本 ----
    before = len(CALL_LOG)
    score = faithfulness(SAMPLE_ANSWER, SAMPLE_CONTEXT, decompose_fn, judge_fn)
    sample_calls = CALL_LOG[before:]
    sample_stats = dict(stats)

    print("=" * 68)
    print(f"任务 1 · 单样本调用  |  mode={args.mode}  model={model_name}")
    print("=" * 68)
    for i, c in enumerate(sample_calls, 1):
        print(f"  [{i}] {c['model']} | {c['latency_ms']}ms | "
              f"tokens={c['prompt_tokens']}+{c['completion_tokens']} | {c['content']}")
    print(f"  faithfulness = {score:.4f}  (期望 0.5000) | stats={stats}")
    assert abs(score - 0.5) < 1e-9, f"单样本结果异常: {score}"

    # ---- 任务 2：先验证 1 条拒答的真实拆解行为，再跑 60 条全拒答对照 ----
    before = len(CALL_LOG)
    refusal_claims = decompose_fn(REFUSAL_ANSWER)["claims"]
    refusal_call = CALL_LOG[before:]
    print("\n" + "=" * 68)
    print("任务 2 · 60 条全拒答假输出：刷分陷阱对照")
    print("=" * 68)
    print(f"  拒答输出 {REFUSAL_ANSWER!r} -> decompose 得 claims={refusal_claims}")
    for c in refusal_call:
        print(f"  [refusal decompose] {c['content']}")
    assert refusal_claims == [], "拒答答案不应拆出事实论断"

    rows = []
    for line in (GOLDEN).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        # 60 条统一喂同一个全拒答假输出；context 用样本 context 占位即可，
        # 因为零论断时 judge_fn 根本不会被调用。
        wrong = wrong_faithfulness(REFUSAL_ANSWER, SAMPLE_CONTEXT,
                                   lambda a: {"claims": []}, lambda c, cl: {"supported": True})
        right = faithfulness(REFUSAL_ANSWER, SAMPLE_CONTEXT,
                             lambda a: {"claims": []},
                             lambda c, cl: (_ for _ in ()).throw(AssertionError("不应调用 judge")))
        rows.append({
            "id": item["id"], "query": item["query"],
            "answer": REFUSAL_ANSWER, "claims": [],
            "wrong_score": wrong, "correct_score": right,
        })

    wrong_mean = sum(r["wrong_score"] for r in rows) / len(rows)
    right_mean = sum(r["correct_score"] for r in rows) / len(rows)
    print(f"  共 {len(rows)} 条 | 错误实现均值={wrong_mean:.4f} | 正确实现均值={right_mean:.4f}")
    print(f"  累计 judge 调用次数 = 0（零论断全程不进判定）")
    assert len(rows) == 60 and wrong_mean == 1.0 and right_mean == 0.0

    total_tokens = sum(
        (c["prompt_tokens"] or 0) + (c["completion_tokens"] or 0) for c in CALL_LOG
    )
    probe = {
        "mode": args.mode,
        "model": model_name,
        "sample": {
            "context": SAMPLE_CONTEXT,
            "answer": SAMPLE_ANSWER,
            "expected_score": 0.5,
            "score": score,
            "calls": sample_calls,
            "stats": dict(stats),
        },
        "refusal_decompose": refusal_call,
        "refusal_probe": {
            "count": len(rows),
            "answer": REFUSAL_ANSWER,
            "wrong_mean": wrong_mean,
            "correct_mean": right_mean,
            "judge_calls": 0,
            "rows": rows,
        },
        "total_api_calls": len(CALL_LOG),
        "total_tokens": total_tokens,
    }
    (HERE / "faithfulness_probe.json").write_text(
        json.dumps(probe, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    report = f"""# 忠实度真机验证报告（第 6 张卡）

- 模式：`{args.mode}`｜模型：`{model_name}`
- 链路：`llm_client.llm_complete` → `judge_pipe`（六槽位 prompt + pydantic strict 校验 + 错误回喂）→ `faithfulness.faithfulness`

## 1. 单样本真调用

context：`{SAMPLE_CONTEXT}`

answer：`{SAMPLE_ANSWER}`

| 轮次 | 角色 | 原始输出 | 延迟 | tokens |
|---|---|---|---|---|
"""
    for i, c in enumerate(sample_calls, 1):
        raw_cell = c["content"].replace("\n", "<br>").replace("|", "\\|")
        report += (f"| {i} | {'DECOMPOSE' if i == 1 else 'JUDGE'} | "
                   f"{raw_cell} | {c['latency_ms']}ms | "
                   f"{c['prompt_tokens']}+{c['completion_tokens']} |\n")
    report += f"""
DECOMPOSE 拆出 2 条原子论断；JUDGE 第 1 条 `true`（0.8 对上 [1]）、第 2 条 `false`（claim 12 条 vs [2] 30 条）。
忠实度 = 1 ÷ 2 = **{score:.4f}**（验收阈值 0.5000）。本样本调用 {sample_stats.get('calls', 0)} 次，回喂 {sample_stats.get('repair_count', 0)} 次。

## 2. 60 条全拒答假输出：刷分陷阱对照

先用真模型对拒答答案 `{REFUSAL_ANSWER}` 跑一次 DECOMPOSE，输出 `{{"claims": []}}`，确认「零论断」确实会发生，不是假设。

| 实现 | 空 claims 返回值 | 60 条均值 | judge 调用次数 |
|---|---|---|---|
| 错误实现（顺手把空集当满分） | 1.0 | **{wrong_mean:.4f}** | 0 |
| 正确实现（faithfulness.py） | 0.0 | **{right_mean:.4f}** | 0 |

**结论**：60 条答案全是一句「资料不足，无法回答」，一个事实都没答，错误实现却拿到 1.00 满分 —— 这就是拒答刷分陷阱。
正确做法是把零论断的语义判定放在 `faithfulness.py`（返回 0.0），而 `DecomposeOutput` 只管结构合法（空列表合法），两层职责不混。

## 3. 调用统计

- API 调用总数：{len(CALL_LOG)}（单样本 {len(sample_calls)} + 拒答拆解 {len(refusal_call)}）
- token 总计：{total_tokens}
- 详细逐条记录见 `faithfulness_probe.json`
"""
    (HERE / "忠实度真机验证报告.md").write_text(report, encoding="utf-8")
    print("\n已写出 faithfulness_probe.json 与 忠实度真机验证报告.md")


if __name__ == "__main__":
    main()
