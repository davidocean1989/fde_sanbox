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

