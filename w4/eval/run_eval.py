"""把 retrieved 与 relevant 接起来，算 30 条平均 recall@5 / mrr，落六字段台账。

复用 metrics.py 的两个函数；不重新实现指标、不改任何标注集。
"""
import csv
import pathlib
from collections import defaultdict

import metrics

ROOT = pathlib.Path(__file__).resolve().parent

CHUNK_VER = "cv2_fixed"
RUN_TAG = "20261218_b"
PROMPT_HASH = "26c5fc13"   # 抄 w4/README.md:47，不猜
TRACE_ID = "—"             # W3 未采集，如实写 —，不编


def main():
    got = defaultdict(list)
    with (ROOT / f"retrieved.{CHUNK_VER}.tsv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            got[r["qid"]].append((int(r["rank"]), r["block_id"]))
    retrieved = {q: [bid for _, bid in sorted(v)] for q, v in got.items()}

    rows = metrics.load_golden_set(ROOT / f"golden_set.{CHUNK_VER}.jsonl")
    recalls, mrrs = [], []
    for d in rows:
        rel = d["relevant"]
        cand = retrieved[d["qid"]]
        recalls.append(metrics.recall_at_k(cand, set(rel)))
        mrrs.append(metrics.mrr(cand, rel))

    recall5 = sum(recalls) / len(recalls)
    mrr = sum(mrrs) / len(mrrs)

    header = ["recall@5", "mrr", "prompt_hash", "trace_id", "chunk_ver", "run_tag"]
    row = [f"{recall5:.4f}", f"{mrr:.4f}", PROMPT_HASH, TRACE_ID, CHUNK_VER, RUN_TAG]
    out = ROOT / "ledger.tsv"
    if out.exists() and out.read_text(encoding="utf-8").strip():
        with out.open(encoding="utf-8", newline="") as f:
            existing = list(csv.DictReader(f, delimiter="\t"))
        if any(r["run_tag"] == RUN_TAG for r in existing):
            raise ValueError(f"run_tag {RUN_TAG} 已在台账里，换一个当日序号")
        with out.open("a", encoding="utf-8", newline="") as f:
            csv.writer(f, delimiter="\t").writerow(row)
    else:
        with out.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t")
            w.writerow(header)
            w.writerow(row)

    nonempty = sum(bool(d["relevant"]) for d in rows)
    print(f"{RUN_TAG}: {len(rows)} 条 (非空 {nonempty} / 空 {len(rows) - nonempty}) "
          f"| recall@5={recall5:.4f} | mrr={mrr:.4f} | 分母取 {len(rows)} 条 -> {out}")


if __name__ == "__main__":
    main()
