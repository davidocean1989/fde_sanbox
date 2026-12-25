"""judge_pipe.py -- 把 W2 的 pydantic 校验 + 错误回喂接到两个 judge 回调上。

llm_complete 由调用方注入（沿用 W2 contracts.py 契约：llm_complete(messages, temperature=0) -> res，
res.content 为字符串），因此本模块可先用假实现单测回喂循环，再无缝换真模型。
faithfulness.py 一行不用改。
"""
from judge_schema import (
    DecomposeOutput,
    JudgeOutput,
    ParseError,
    parse_json,
)
from prompts import (
    DECOMPOSE_RETRY_HINT,
    DECOMPOSE_SYSTEM_PROMPT,
    JUDGE_RETRY_HINT,
    JUDGE_SYSTEM_PROMPT,
)


class RepairExhausted(Exception):
    """max_repair 次修复后仍未通过结构校验；绝不静默返回 None 或默认值。"""

    def __init__(self, last_error: ParseError, repair_count: int, messages: list[dict]):
        super().__init__(f"回喂 {repair_count} 次后仍失败: {last_error.kind} | {last_error.message}")
        self.last_error = last_error
        self.repair_count = repair_count
        self.messages = messages


def _call_with_repair(
    llm_complete,
    system_prompt: str,
    user_prompt: str,
    model,
    retry_hint: str,
    max_repair: int,
):
    """一次 judge 调用：校验成功返回 (dict, repair_count, messages)；失败回喂，耗尽抛 RepairExhausted。"""
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    last_error = None
    for attempt in range(max_repair + 1):
        res = llm_complete(messages, temperature=0)
        raw = res.content
        try:
            return parse_json(raw, model).model_dump(), attempt, messages
        except ParseError as e:
            last_error = e
            messages += [
                {"role": "assistant", "content": raw},
                {"role": "user", "content": f"{retry_hint}\n\n校验错误：\n{e.message}"},
            ]
    raise RepairExhausted(last_error, max_repair, messages)


def make_decompose_fn(llm_complete, max_repair: int = 1, stats: dict | None = None):
    """返回 faithfulness.py 所需的 decompose_fn(answer) -> {"claims": [...]}。"""
    def decompose_fn(answer: str) -> dict:
        obj, repairs, _ = _call_with_repair(
            llm_complete,
            DECOMPOSE_SYSTEM_PROMPT,
            f"<answer> = {answer}",
            DecomposeOutput,
            DECOMPOSE_RETRY_HINT,
            max_repair,
        )
        if stats is not None:
            stats["calls"] = stats.get("calls", 0) + 1
            stats["repair_count"] = stats.get("repair_count", 0) + repairs
        return obj
    return decompose_fn


def make_judge_fn(llm_complete, max_repair: int = 1, stats: dict | None = None):
    """返回 faithfulness.py 所需的 judge_fn(context, claim) -> {"supported": bool}。"""
    def judge_fn(context: str, claim: str) -> dict:
        obj, repairs, _ = _call_with_repair(
            llm_complete,
            JUDGE_SYSTEM_PROMPT,
            f"<context> = {context}\n<claim> = {claim}",
            JudgeOutput,
            JUDGE_RETRY_HINT,
            max_repair,
        )
        if stats is not None:
            stats["calls"] = stats.get("calls", 0) + 1
            stats["repair_count"] = stats.get("repair_count", 0) + repairs
        return obj
    return judge_fn


if __name__ == "__main__":
    from types import SimpleNamespace
    from faithfulness import faithfulness

    class FakeLLM:
        def __init__(self, script):
            self.script = script
            self.seen = []

        def __call__(self, messages, temperature=0):
            assert temperature == 0, "judge 调用必须 T=0"
            self.seen.append([dict(m) for m in messages])
            idx = len(self.seen) - 1
            return SimpleNamespace(content=self.script[idx])

    CONTEXT = "[1] 测试精准度判定的阈值设定为 0.8。[2] 本次评测共 30 条样本。"
    CLAIMS = [
        "测试精准度判定的阈值是 0.8[1]",
        "测试数据一共有 12 条[2]",
    ]

    # 验收 1：首轮全合法 -> 0.5000, repair_count=0
    fake1 = FakeLLM([
        '{"claims": ["测试精准度判定的阈值是 0.8[1]", "测试数据一共有 12 条[2]"]}',
        '{"supported": true}',
        '{"supported": false}',
    ])
    stats1 = {}
    score1 = faithfulness(
        "测试精准度判定的阈值是 0.8[1]，测试数据一共有 12 条[2]。",
        CONTEXT,
        make_decompose_fn(fake1, stats=stats1),
        make_judge_fn(fake1, stats=stats1),
    )
    assert score1 == 0.5 and stats1 == {"calls": 3, "repair_count": 0}, (score1, stats1)
    print(f"验收1 首轮合法: faithfulness={score1:.4f} | {stats1}")

    # 验收 2：JUDGE 首轮返回字符串 "true" -> 回喂修复, repair_count=1
    fake2 = FakeLLM([
        '{"claims": ["测试精准度判定的阈值是 0.8[1]", "测试数据一共有 12 条[2]"]}',
        '{"supported": "true"}',
        '{"supported": true}',
        '{"supported": false}',
    ])
    stats2 = {}
    score2 = faithfulness(
        "测试精准度判定的阈值是 0.8[1]，测试数据一共有 12 条[2]。",
        CONTEXT,
        make_decompose_fn(fake2, stats=stats2),
        make_judge_fn(fake2, stats=stats2),
    )
    assert score2 == 0.5 and stats2 == {"calls": 3, "repair_count": 1}, (score2, stats2)
    repair_msgs = fake2.seen[2]
    assert any(m["role"] == "assistant" and m["content"] == '{"supported": "true"}' for m in repair_msgs)
    assert any(m["role"] == "user" and JUDGE_RETRY_HINT in m["content"] and "校验错误：" in m["content"]
               for m in repair_msgs)
    print(f"验收2 回喂修复: faithfulness={score2:.4f} | {stats2} | 原始输出与 RETRY_HINT 均在 messages 中")

    # 验收 3：max_repair=0 且首轮坏 -> 抛 RepairExhausted，绝不静默兜底
    fake3 = FakeLLM(['{"supported": "true"}'])
    try:
        make_judge_fn(fake3, max_repair=0)(CONTEXT, CLAIMS[0])
        raise AssertionError("应抛 RepairExhausted")
    except RepairExhausted as e:
        assert e.last_error.kind == "type" and e.repair_count == 0
        print(f"验收3 耗尽出口: RepairExhausted | kind={e.last_error.kind}")
