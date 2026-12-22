"""词法检索基线：BM25 over 字符 1/2-gram，纯标准库。

遍历 chunk_ver.tsv 的全部版本，对每个版本读 chunks/<ver>/ 与
golden_set.<ver>.jsonl 的 query，输出 retrieved.<ver>.tsv。
不算指标、不填台账、不碰 relevant。
"""
import argparse
import csv
import json
import math
import pathlib
import re
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent
K1 = 1.5
B = 0.75
TOP_K = 5

TOKEN_RE = re.compile(r"[a-z0-9]+|[\u4e00-\u9fff]")


def tokens(text):
    base = TOKEN_RE.findall(text.lower())
    return base + [a + b for a, b in zip(base, base[1:])]


def run_one(ver, top_k, suffix):
    chunk_dir = ROOT / "chunks" / ver
    docs = []
    for p in sorted(chunk_dir.glob("*.md")):
        tf = Counter(tokens(p.read_text(encoding="utf-8")))
        docs.append((p.stem, tf, sum(tf.values())))
    n = len(docs)
    avgdl = sum(length for _, _, length in docs) / n

    df = Counter()
    for _, tf, _ in docs:
        df.update(tf.keys())
    idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    with (ROOT / f"golden_set.{ver}.jsonl").open(encoding="utf-8") as f:
        queries = [(d["id"], d["query"]) for d in (json.loads(l) for l in f if l.strip())]

    out = ROOT / f"retrieved.{ver}{suffix}.tsv"
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["id", "rank", "block_id"])
        for qid, query in queries:
            qt = Counter(tokens(query))
            scored = []
            for bid, tf, length in docs:
                score = 0.0
                for t in qt:
                    freq = tf.get(t, 0)
                    if freq:
                        score += idf.get(t, 0.0) * (freq * (K1 + 1)) / (
                            freq + K1 * (1 - B + B * length / avgdl)
                        )
                scored.append((score, bid))
            scored.sort(key=lambda x: (-x[0], x[1]))
            for rank, (_, bid) in enumerate(scored[:top_k], 1):
                w.writerow([qid, rank, bid])
    print(f"{ver}: {n} 块, {len(queries)} query, Top-{top_k} -> {out} "
          f"({len(queries) * top_k} 行数据)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--top-k", type=int, default=TOP_K)
    ap.add_argument("--suffix", default="", help="输出文件名后缀，如 .k20")
    args = ap.parse_args()
    with (ROOT / "chunk_ver.tsv").open(encoding="utf-8-sig", newline="") as f:
        vers = [r["chunk_ver"] for r in csv.DictReader(f, delimiter="\t")]
    for ver in vers:
        run_one(ver, args.top_k, args.suffix)


if __name__ == "__main__":
    main()
