"""把文档级 golden_set 映射到切分后的块级 golden_set。

沿用 W4 口径：每条 relevant_ids 只标「答案所在的那一个块」，不是该文档的全部块。
cv1 用分节顺序定位；cv2 按 cv1 答案块的起始行落到对应的硬切块。
输出 golden_set.cv1_heading.jsonl / golden_set.cv2_fixed.jsonl。
"""
import csv
import json
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent

# 答案块在 cv1_heading 分节中的序号（1-based），逐条读原文按标注手册 R1 定位
ANSWER_SEQ = {
    "g01": 3,  "g02": 3,  "g03": 1,  "g04": 2,  "g05": 3,
    "g06": 3,  "g07": 3,  "g08": 2,  "g09": 3,  "g10": 1,
    "g11": 1,  "g12": 2,  "g13": 2,  "g14": 3,  "g15": 7,
    "g16": 3,  "g17": 2,  "g18": 5,  "g19": 3,  "g20": 3,
    "g21": 4,  "g22": 2,  "g23": 4,  "g24": 2,  "g25": 2,
    "g26": 2,  "g27": 3,  "g28": 4,  "g29": 2,  "g30": 2,
    "g31": 2,  "g32": 3,  "g33": 3,  "g34": 2,  "g35": 2,
    "g36": 2,  "g37": 4,  "g38": 2,  "g39": 4,  "g40": 3,
    "g41": 2,  "g42": 2,  "g43": 2,  "g44": 3,  "g45": 2,
}


# cv1 答案块跨多个 cv2 硬切块时，用原文精确行号定位（其余按答案块起始行）
ANSWER_LINE = {"g15": 166}   # 「ChatGPT 只能读不能删」在 自建RAG库方案 L166


def load_map(ver):
    with (ROOT / f"chunk_map.{ver}.tsv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    bydoc = defaultdict(list)
    for r in rows:
        bydoc[r["doc"]].append(r)
    return bydoc


def main():
    golden = [
        json.loads(l)
        for l in (ROOT / "golden_set.jsonl").read_text(encoding="utf-8").splitlines()
        if l.strip()
    ]
    cv1 = load_map("cv1_heading")
    cv2 = load_map("cv2_fixed")

    with_ids = [g for g in golden if g["relevant_ids"]]
    assert len(with_ids) == 45, f"有 relevant 的题数异常: {len(with_ids)}"
    assert set(ANSWER_SEQ) == {g["id"] for g in with_ids}, "答案块映射与 golden 不匹配"

    for ver, bydoc in (("cv1_heading", cv1), ("cv2_fixed", cv2)):
        out = []
        for g in golden:
            item = dict(g)
            if g["relevant_ids"]:
                assert len(g["relevant_ids"]) == 1, f"{g['id']} 多文档映射未实现"
                doc = g["relevant_ids"][0]
                seq = ANSWER_SEQ[g["id"]]
                c1 = cv1[doc][seq - 1]
                if ver == "cv1_heading":
                    bid = c1["new_block_id"]
                else:
                    line = ANSWER_LINE.get(g["id"], int(c1["start_line"]))
                    hit = [r for r in bydoc[doc]
                           if int(r["start_line"]) <= line <= int(r["end_line"])]
                    assert len(hit) == 1, f"{g['id']} cv2 定位到 {len(hit)} 块"
                    bid = hit[0]["new_block_id"]
                item["relevant_ids"] = [bid]
            out.append(item)

        p = ROOT / f"golden_set.{ver}.jsonl"
        p.write_text(
            "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in out),
            encoding="utf-8",
        )
        print(f"{ver}: {len(out)} 条 -> {p}")


if __name__ == "__main__":
    main()
