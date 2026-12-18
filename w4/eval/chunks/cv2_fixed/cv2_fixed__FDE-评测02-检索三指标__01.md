---
title: FDE-评测02-检索三指标
tags: [fde, 评测, Recall, MRR, nDCG, 原子知识点]
updated_at: 2026-11-04
source: workbuddy
---

## 一句话
三个指标够用，但 Recall@k 是核心 —— **召回是 RAG 的天花板，召回不到，生成再好也没用**。

| 指标 | 含义 | 什么时候看它 |
|---|---|---|
| Recall@k | 前 k 个结果里覆盖了多少比例的正确文档 | 最核心，每天跑 |
| MRR | 第一个正确结果排在第几位的倒数的平均 | 看排序质量，尤其只有一个正确答案时 |
| nDCG@k | 考虑排序位置和分级相关性的加权指标 | 有「不同程度相关」的标注时用，比 MRR 更细 |

## 实现
```python
def recall_at_k(retrieved, relevant, k=5):
    if not relevant: return 0.0
    return len(set(retrieved[:k]) & relevant) / len(relevant)

def mrr(retrieved, relevant):
    for rank, doc_id in enumerate(retrieved, start=1):
        if doc_id in relevant: return 1.0 / rank
    return 0.0
```
nDCG：`dcg = Σ gains[d] / log2(i+1)`，再除以 ideal DCG。

## 基线纪律
跑基线、记数字、设阈值。报告里「Recall@5 从 0.62 提到 0.81」这种数字，比任何自我评价都有说服力。

## 出处
《FDE-12周转型教程》5.3；《FDE-12周逐日执行手册-融合版》W5 D2
