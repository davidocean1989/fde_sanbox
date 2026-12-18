---
title: FDE-RAG03-混合检索与RRF
tags: [fde, RAG, 混合检索, RRF, BM25, 原子知识点]
updated_at: 2026-11-04
source: workbuddy
---

## 一句话
向量检索擅长「语义相近」，不擅长「精确匹配」。政企场景里大量查询是精确的（文号、地名、专有名词、法规条款号），只做向量，这类查询必挂。

## 标准做法
BM25（或全文索引）和向量各召回 top 50，用 RRF 融合。RRF 只用排名不用分数，天然规避两种分数量纲不可比的问题。

**公式**：`score(d) = Σ 1 / (k + rank_i(d))`，k 常取 60。

```python
def rrf_fuse(ranked_lists, k=60, top_n=20):
    scores = defaultdict(float)
    for lst in ranked_lists:
        for rank, (doc_id, _score) in enumerate(lst, start=1):
            scores[doc_id] += 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda x: -x[1])[:top_n]
```

## 别做的两件事
1. **不要手动加权求和**（如 `0.7*dense + 0.3*sparse`）。分数分布完全不同，权重调不出来，换个数据集就失效。用 RRF。
2. **不要忘记去重**。同一个块被两个检索器召回，RRF 会算两次分 —— 这其实是 RRF 的特性（多次命中 = 更相关），但要确认 `doc_id` 一致，否则会重复占位。

## 出处
《FDE-12周转型教程》3.3；《FDE-12周逐日执行手册-融合版》W4 D5
