## eval 进 CI
```python
report = {"tag": tag, "n": len(data),
          "recall@5": round(mean(rec), 4), "mrr": round(mean(mrr_s), 4),
          "failures": [q for q, r in zip(queries, rec) if r == 0][:20]}
assert report["recall@5"] >= 0.72, f"召回回退：{report['recall@5']}"   # 阈值卡口
```
要点：**阈值卡口让 CI 变红**，否则没人看报告；**失败样本必须留档**，否则报告没有诊断价值。

