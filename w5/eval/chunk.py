"""按 chunk_ver.tsv 的规则把 data/ 切成块（一次跑出规则表里所有版本）。

产出：chunks/<ver>/ 目录 + chunk_map.<ver>.tsv。
不做检索、不算指标、不碰 golden_set.jsonl。
"""
import csv
import pathlib
import re
import shutil

ROOT = pathlib.Path(__file__).resolve().parent
DATA = ROOT.parent / "data"
VER_FILE = ROOT / "chunk_ver.tsv"
HEAD_RE = re.compile(r"^##\s")          # cv1_heading 按二级标题分节
LIMIT_RE = re.compile(r"块上限\s*(\d+)\s*行")


def read_rules():
    """从 chunk_ver.tsv 读全部版本规则；rule 与实现不一致就报错。"""
    with VER_FILE.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    if not rows:
        raise ValueError("chunk_ver.tsv 里没有规则")

    rules, seen = [], set()
    for r in rows:
        ver, rule = r["chunk_ver"], r["rule"]
        if ver in seen:
            raise ValueError(f"chunk_ver 重复: {ver}")
        seen.add(ver)
        m = LIMIT_RE.search(rule)
        if not m:
            raise ValueError(f"{ver}: rule 里没有可数的块上限")
        if "重叠 0 行" not in rule:
            raise ValueError(f"{ver}: rule 与实现不一致（要求重叠 0 行）")
        if "按行硬切" not in rule:
            raise ValueError(f"{ver}: rule 与实现不一致（超限须按行硬切）")
        if ver == "cv1_heading" and "按 ## 标题切" not in rule:
            raise ValueError(f"{ver}: rule 缺少标题切分声明")
        rules.append((ver, int(m.group(1))))
    return rules


def sections_of(lines, limit, ver):
    """按版本切分；返回 (start, end, heading)，0-based 左闭右开。"""
    if ver == "cv2_fixed":
        return [(s, min(s + limit, len(lines)), "")
                for s in range(0, len(lines), limit)]
    if ver == "cv1_heading":
        heads = [i for i, l in enumerate(lines) if HEAD_RE.match(l)]
        # 与 W4 同口径：自第一个 ## 起分节，之前的 H1/前言不单独成块
        bounds = (heads if heads else [0]) + [len(lines)]
        out = []
        for j in range(len(bounds) - 1):
            a, b = bounds[j], bounds[j + 1]
            heading = lines[a].lstrip("# ").strip() if heads else ""
            for s in range(a, b, limit):
                out.append((s, min(s + limit, b), heading))
        return out
    raise ValueError(f"没有 {ver} 的切分实现，规则与实现脱节")


def main():
    docs = sorted(DATA.glob("*.md"))
    for ver, limit in read_rules():
        out_dir = ROOT / "chunks" / ver
        if out_dir.exists():
            shutil.rmtree(out_dir)
        out_dir.mkdir(parents=True)

        map_path = ROOT / f"chunk_map.{ver}.tsv"
        n = 0
        with map_path.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t")
            w.writerow(["new_block_id", "doc", "start_line", "end_line", "heading"])
            for doc in docs:
                lines = doc.read_text(encoding="utf-8").splitlines()
                for seq, (s, e, heading) in enumerate(sections_of(lines, limit, ver), 1):
                    bid = f"{ver}__{doc.stem}__{seq:02d}"
                    (out_dir / f"{bid}.md").write_text(
                        "\n".join(lines[s:e]) + "\n", encoding="utf-8"
                    )
                    w.writerow([bid, doc.stem, s + 1, e, heading])
                    n += 1
        print(f"{ver}: {len(docs)} 篇 -> {n} 块 | {out_dir} | {map_path}")


if __name__ == "__main__":
    main()
