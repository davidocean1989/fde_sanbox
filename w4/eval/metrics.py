"""检索层两个指标 + 一个读标注集的辅助函数。

recall_at_k / mrr 与 FDE-评测02-检索三指标.md:19-26 逐行一致。
不做检索、不填台账、不跑真实指标。
"""
import json
import pathlib

GOLDEN_SET = pathlib.Path(__file__).resolve().parent / "golden_set.jsonl"


def recall_at_k(retrieved, relevant, k=5):
    if not relevant: return 0.0
    return len(set(retrieved[:k]) & relevant) / len(relevant)


def mrr(retrieved, relevant):
    for rank, doc_id in enumerate(retrieved, start=1):
        if doc_id in relevant: return 1.0 / rank
    return 0.0


def load_golden_set(path=GOLDEN_SET):
    """只读 golden_set.jsonl，返回 list[dict]。不判定、不转换类型。"""
    with pathlib.Path(path).open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


if __name__ == "__main__":
    retrieved = ["A", "B", "C"]
    relevant = ["B"]

    print("recall@5 =", recall_at_k(retrieved, set(relevant)))
    print("mrr      =", mrr(retrieved, relevant))
    print("recall@5 (relevant=[]) =", recall_at_k(retrieved, set()))
    print("mrr      (relevant=[]) =", mrr(retrieved, []))

    rows = load_golden_set()
    print("golden_set 行数 =", len(rows), "| 首行 qid =", rows[0]["qid"])
