## 必须可降级
```python
try:
    async with httpx.AsyncClient(timeout=3.0) as c:
        ... 调 rerank 服务 ...
except Exception:
    # 降级：保持原序，但要埋点，否则你永远不知道它在挂
    return [(i, 1.0 - i * 0.01) for i in range(min(top_n, len(docs)))]
```
两个要点：
1. 超时给短（3 秒），重排不该拖垮主链路。
2. 降级时**必须埋点记录**，否则重排服务挂了几个月你都不知道，只是隐约觉得效果变差了。

