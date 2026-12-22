"""检索层三指标：Recall@k / MRR@k / nDCG@k，全部手写。

W5 golden 的 relevant_ids 是二值标注（只标答案所在块），没有分级相关性，
故 nDCG 的 gain 取 1/0；ideal DCG 用「相关块数」算，不是用检索池全量。
不检索、不填台账、不跑真实数据。
"""
import json
import math
import pathlib


def recall_at_k(retrieved, relevant, k=5):
    """前 k 个结果覆盖了多少比例的正确块；无正例记 0。"""
    if not relevant:
        return 0.0
    return len(set(retrieved[:k]) & set(relevant)) / len(relevant)


def mrr_at_k(retrieved, relevant, k=5):
    """第一个正确块排位倒数的平均；只看前 k 个，无正例记 0。"""
    for rank, bid in enumerate(retrieved[:k], start=1):
        if bid in relevant:
            return 1.0 / rank
    return 0.0


def ndcg_at_k(retrieved, relevant, k=5):
    """二值 gain 的 nDCG：DCG = Σ 1/log2(i+2)（命中位），除 ideal DCG。"""
    if not relevant:
        return 0.0
    rel = set(relevant)
    dcg = sum(1.0 / math.log2(i + 2)
              for i, bid in enumerate(retrieved[:k]) if bid in rel)
    ideal = sum(1.0 / math.log2(i + 2)
                for i in range(min(len(rel), k)))
    return dcg / ideal if ideal else 0.0


def load_golden_set(path):
    """只读 golden_set.jsonl，返回 list[dict]。不判定、不转换类型。"""
    with pathlib.Path(path).open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


if __name__ == "__main__":
    retrieved = ["A", "B", "C"]
    relevant = ["B"]
    print("recall@5 =", recall_at_k(retrieved, relevant))
    print("mrr@5    =", mrr_at_k(retrieved, relevant))
    print("ndcg@5   =", round(ndcg_at_k(retrieved, relevant), 4))
    print("空 relevant 三项 =",
          recall_at_k(retrieved, set()), mrr_at_k(retrieved, []), ndcg_at_k(retrieved, set()))
