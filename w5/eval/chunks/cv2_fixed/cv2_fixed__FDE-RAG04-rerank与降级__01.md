---
title: FDE-RAG04-rerank与降级
tags: [fde, RAG, rerank, 重排, 降级, 原子知识点]
updated_at: 2026-11-04
source: workbuddy
---

## 一句话
召回阶段追求「不漏」，rerank 阶段追求「精准」。这是整条链路里性价比最高的一步。

## 做法
交叉编码器（如 `BAAI/bge-reranker-v2-m3`）把 query 和 doc 拼在一起过模型，精度远高于向量余弦相似度，代价是慢 —— **所以只对 top 50 做，不要对全库做**。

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

## 量化产出
接完 rerank 要能回答：它带来多少精度提升、付出多少延迟代价。这两个数字要一起报，只报提升是外行。

## 出处
《FDE-12周转型教程》3.4；《FDE-12周逐日执行手册-融合版》W4 D5
