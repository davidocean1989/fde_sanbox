"""把 retrieved 与 relevant 接起来，跑两版本三指标基线，落台账与报告数据。

复用 metrics.py 的三个函数；不重新实现指标、不改标注集。
"""
import argparse
import csv
import json
import pathlib
from collections import defaultdict

import metrics

ROOT = pathlib.Path(__file__).resolve().parent
RUN_TAG = "20261221_a"
TRACE_ID = "—"          # W3 未采集，如实写 —
QUERY_MODE = "bm25_char12"   # 具体 k 在 query_mode 里拼接


def load_retrieved(ver, suffix):
    got = defaultdict(list)
    with (ROOT / f"retrieved.{ver}{suffix}.tsv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            got[r["id"]].append((int(r["rank"]), r["block_id"]))
    return {q: [bid for _, bid in sorted(v)] for q, v in got.items()}


def evaluate(ver, k, suffix):
    retrieved = load_retrieved(ver, suffix)
    rows = metrics.load_golden_set(ROOT / f"golden_set.{ver}.jsonl")
    rkey, mkey, nkey = f"recall@{k}", f"mrr@{k}", f"ndcg@{k}"
    per = []
    for d in rows:
        rel = d["relevant_ids"]
        cand = retrieved[d["id"]]
        per.append({
            "id": d["id"],
            "layer": d["layer"],
            "has_relevant": bool(rel),
            rkey: metrics.recall_at_k(cand, set(rel), k),
            mkey: metrics.mrr_at_k(cand, set(rel), k),
            nkey: metrics.ndcg_at_k(cand, set(rel), k),
        })
    n = len(per)
    def mean(key, subset=None):
        xs = [p[key] for p in per if subset is None or subset(p)]
        return sum(xs) / len(xs) if xs else 0.0
    summary = {
        "k": k,
        "n": n,
        "n_filled": sum(p["has_relevant"] for p in per),
        rkey: mean(rkey),
        mkey: mean(mkey),
        nkey: mean(nkey),
        f"{rkey}_filled": mean(rkey, lambda p: p["has_relevant"]),
        f"{mkey}_filled": mean(mkey, lambda p: p["has_relevant"]),
        f"{nkey}_filled": mean(nkey, lambda p: p["has_relevant"]),
        "by_layer": {
            lay: {
                "n": sum(1 for p in per if p["layer"] == lay),
                rkey: mean(rkey, lambda p: p["layer"] == lay),
                mkey: mean(mkey, lambda p: p["layer"] == lay),
                nkey: mean(nkey, lambda p: p["layer"] == lay),
            }
            for lay in ("normal", "boundary", "anomaly", "ood")
        },
    }
    (ROOT / f"per_query.{ver}{suffix}.jsonl").write_text(
        "".join(json.dumps(p, ensure_ascii=False) + "\n" for p in per), encoding="utf-8"
    )
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--top-k", type=int, default=5)
    ap.add_argument("--suffix", default="", help="输出文件名后缀，如 .k20")
    ap.add_argument("--run-tag", default=RUN_TAG)
    args = ap.parse_args()
    k, suffix = args.top_k, args.suffix
    rkey, mkey, nkey = f"recall@{k}", f"mrr@{k}", f"ndcg@{k}"

    results = {}
    with (ROOT / "chunk_ver.tsv").open(encoding="utf-8-sig", newline="") as f:
        vers = [r["chunk_ver"] for r in csv.DictReader(f, delimiter="\t")]
    for ver in vers:
        results[ver] = evaluate(ver, k, suffix)

    out = ROOT / f"ledger{suffix}.tsv"
    header = ["chunk_ver", "n", "n_filled", rkey, mkey, nkey,
              f"{rkey}_filled", f"{mkey}_filled", f"{nkey}_filled",
              "query_mode", "run_tag", "trace_id"]
    write_header = not out.exists() or not out.read_text(encoding="utf-8").strip()
    with out.open("a", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        if write_header:
            w.writerow(header)
        for ver in vers:
            r = results[ver]
            w.writerow([ver, r["n"], r["n_filled"],
                        f"{r[rkey]:.4f}", f"{r[mkey]:.4f}", f"{r[nkey]:.4f}",
                        f"{r[f'{rkey}_filled']:.4f}", f"{r[f'{mkey}_filled']:.4f}",
                        f"{r[f'{nkey}_filled']:.4f}", f"{QUERY_MODE}_k{k}", args.run_tag, TRACE_ID])

    (ROOT / f"eval_summary{suffix}.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    for ver in vers:
        r = results[ver]
        print(f"{ver}: n={r['n']} (有relevant {r['n_filled']}) | "
              f"{rkey}={r[rkey]:.4f} {mkey}={r[mkey]:.4f} {nkey}={r[nkey]:.4f}")
    print("->", out, f"| eval_summary{suffix}.json | per_query.<ver>{suffix}.jsonl")


if __name__ == "__main__":
    main()
