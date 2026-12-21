"""按 chunk_ver.tsv 的规则把 data/ 切成块。

只产出两个东西：chunks/<ver>/ 目录、chunk_map.<ver>.tsv。
不做检索、不算指标、不碰 golden_set.jsonl。
"""
import csv
import pathlib
import re
import shutil

ROOT = pathlib.Path(__file__).resolve().parent
DATA = ROOT.parent / "data"
VER_FILE = ROOT / "chunk_ver.tsv"
CHUNK_VER = "cv2_fixed"
HEAD_RE = re.compile(r"^##\s")#其实匹配的是二级标题，cv1_heading 版本按二级标题分节
LIMIT_RE = re.compile(r"块上限\s*(\d+)\s*行")


def read_rule(ver=CHUNK_VER):
    """按 chunk_ver 取规则表里唯一那一行；参数不硬编码在代码里。"""
    with VER_FILE.open(encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f, delimiter="\t") if r["chunk_ver"] == ver]
    if len(rows) != 1:
        raise ValueError(f"chunk_ver.tsv 里没有唯一匹配 {ver} 的规则")
    rule = rows[0]["rule"]
    m = LIMIT_RE.search(rule)
    if not m:
        raise ValueError("rule 里没有可数的块上限")
    if "重叠 0 行" not in rule or "按行硬切" not in rule:
        raise ValueError("rule 与切分实现不一致")
    return ver, int(m.group(1))




def sections_of(lines, limit, ver):
    """按版本分支切分；返回 (start, end, heading)，0-based 左闭右开。"""
    if ver == "cv2_fixed":
        return [(s, min(s + limit, len(lines)), "")
                for s in range(0, len(lines), limit)]# 返回的是每个块的 (start, end, heading) 元组列表
    if ver == "cv1_heading":
        heads = [i for i, l in enumerate(lines) if HEAD_RE.match(l)]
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
    ver, limit = read_rule()

    out_dir = ROOT / "chunks" / ver
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)

    map_path = ROOT / f"chunk_map.{ver}.tsv"
    n = 0
    with map_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["new_block_id", "doc", "start_line", "end_line", "heading"])
        for doc in sorted(DATA.glob("*.md")):
            lines = doc.read_text(encoding="utf-8").splitlines()
            for seq, (s, e, heading) in enumerate(sections_of(lines, limit, ver), 1):
                bid = f"{ver}__{doc.stem}__{seq:02d}"
                (out_dir / f"{bid}.md").write_text(
                    "\n".join(lines[s:e]) + "\n", encoding="utf-8"
                )
                w.writerow([bid, doc.stem, s + 1, e, heading])
                n += 1

    print(f"{ver}: {len(list(DATA.glob('*.md')))} 篇 -> {n} 块 | {out_dir} | {map_path}")


if __name__ == "__main__":
    main()
