#!/usr/bin/env python3
"""从 w5/data/ 生成 blocks.tsv：一行一块，块号 = 文件名去 .md。"""

from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
OUT = HERE / "blocks.tsv"

# 1. 取全部 md，按文件名排序 —— 排序保证每次跑出的文件完全一致（可复现）
files = sorted(DATA.glob("*.md"))

# 2. 一行一块：块号<TAB>相对路径，无表头
#    块号 = 文件名去掉 .md；路径从 eval/ 出发是 ../data/
lines = [f"{p.stem}\t../data/{p.name}" for p in files]

# 3. 自检：块号唯一（否则 relevant_ids 会指错块）、相对路径真存在、行数对得上
ids = [p.stem for p in files]
assert len(ids) == len(set(ids)), "块号重复"
assert all((HERE / line.split("\t")[1]).exists() for line in lines), "相对路径不存在"
assert len(lines) == len(files), "行数与 md 数不一致"

OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"写入 {OUT}：{len(lines)} 行")
