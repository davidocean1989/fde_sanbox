"""Faithfulness（忠实度）计算：DECOMPOSE 拆论断 -> 逐条 JUDGE 判支持 -> 求比例。

纯函数实现，decompose_fn / judge_fn 由调用方注入，便于先用假回调做单测，
再接 W2 的「六槽位 prompt + pydantic 校验 + 错误回喂」管道。
"""


def faithfulness(answer: str, context: str, decompose_fn, judge_fn) -> float:
    """计算答案相对 context 的忠实度。

    decompose_fn(answer) -> {"claims": [str, ...]}
    judge_fn(context, claim) -> {"supported": bool}   # 每条 claim 各调一次

    零论断（如全拒答「资料不足，无法回答。」）返回 0.0：
    没有任何事实被核实过，不能白拿满分。
    """
    decomposed = decompose_fn(answer)
    claims = decomposed["claims"]

    if not claims:
        return 0.0

    supported = sum(1 for claim in claims if judge_fn(context, claim)["supported"])
    return supported / len(claims)


if __name__ == "__main__":
    CTX = "[1] 测试精准度判定的阈值设定为 0.8。[2] 本次评测共 30 条样本。"

    # 案例 1：全拒答 -> 零论断 -> 0.0（若错误返回 1.0 即为拒答刷分）
    def refuse_decompose(answer):
        return {"claims": []}

    def never_judge(context, claim):
        raise AssertionError("零论断时不应调用 judge_fn")

    f_refuse = faithfulness("资料不足，无法回答。", CTX, refuse_decompose, never_judge)
    print(f"案例1 全拒答: {f_refuse:.4f}  (期望 0.0000)")
    assert f_refuse == 0.0

    # 案例 2：2 条 claim，第 1 条支持、第 2 条不支持 -> 0.5
    CLAIMS = [
        "测试精准度判定的阈值是 0.8[1]",
        "测试数据一共有 12 条[2]",
    ]
    calls = []

    def two_decompose(answer):
        return {"claims": list(CLAIMS)}

    def two_judge(context, claim):
        calls.append(claim)
        return {"supported": claim == CLAIMS[0]}

    f_two = faithfulness("两条事实的答案", CTX, two_decompose, two_judge)
    print(f"案例2 两论断: {f_two:.4f}  (期望 0.5000) | judge_fn 调用 {len(calls)} 次")
    assert f_two == 0.5
    assert len(calls) == 2, "每条 claim 必须各调一次 judge_fn"

    # 案例 3：3 条论断支持 2 条 -> 0.6667（对应教程示例）
    three_claims = ["论断A", "论断B", "论断C"]
    f_three = faithfulness(
        "三条事实的答案",
        CTX,
        lambda a: {"claims": three_claims},
        lambda c, cl: {"supported": cl != "论断C"},
    )
    print(f"案例3 三论断: {f_three:.4f}  (期望 0.6667)")
    assert abs(f_three - 2 / 3) < 1e-9

    print("自检通过")
