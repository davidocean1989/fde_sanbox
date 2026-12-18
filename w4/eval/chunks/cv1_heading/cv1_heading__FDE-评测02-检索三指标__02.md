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

