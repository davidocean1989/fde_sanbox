## D.3 Embedding 走外部 API：这是本方案的核心取舍

2C4G 装不下本地 embedding 模型，那就**不装**。把最耗资源的环节外包出去：

| 方案 | 成本 | 中文质量 | 备注 |
|---|---|---|---|
| **硅基流动 BAAI/bge-m3** | **目前免费** | SOTA，1024 维 | 首选。境外机访问有 300–500ms 延迟，对批量入库无感 |
| OpenAI text-embedding-3-small | $0.02 / 百万 token | 良好 | 备用。境外机访问更快更稳 |
| 本地 fastembed bge-small-zh | 免费，占 200MB 内存 | 中等，512 维 | 只在降级库用 |

算笔账：5000 个片段 × 500 token ≈ 250 万 token，OpenAI 那条路也只要 **¥0.4**。跟省下的一台高配服务器相比，可以忽略。

### ⚠️ 三条必须记住的规矩

**一、维度一旦选定就不要改。** `EMBED_DIM` 写死 1024。换 providers 若维度不同，整个库必须重建——向量维度不一致，Qdrant 会直接拒绝写入。

**二、不同模型不能混查。** bge-m3 和 OpenAI 的向量空间完全不同。即使维度对齐（用 `dimensions` 参数），**主备切换也只是"应急能用"，不是无感热备**——切过去的那一刻，库里存的还是主模型的向量，检索质量会明显下降。真正的解法见下条。

**三、真正可用的降级是"双库"，不是"切换 provider"。** 入库时用本地小模型再建一个独立的 `kb_local`（512 维），主 API 挂掉时查它：

```bash
# 主库：API embedding，1024 维
docker compose run --rm mcp python index_docs.py --init
docker compose run --rm mcp python index_docs.py --input ./docs

# 降级库：本地小模型，512 维（离线跑，CPU 慢但一次性）
EMBED_PROVIDER=local EMBED_MODEL=BAAI/bge-small-zh-v1.5 \
COLLECTION=kb_local EMBED_DIM=512 \
docker compose run --rm mcp python index_docs.py --init
EMBED_PROVIDER=local EMBED_MODEL=BAAI/bge-small-zh-v1.5 \
COLLECTION=kb_local EMBED_DIM=512 \
docker compose run --rm mcp python index_docs.py --input ./docs
```

然后在 `.env` 里加 `FALLBACK_COLLECTION=kb_local`，服务端已内置：主检索抛异常时自动切降级库，返回值里带 `"degraded": true`，ChatGPT 会知道这批结果质量打折。

双写的代价：入库时多花几分钟 CPU，多占 10MB 存储。换来的好处是**"API 服务商跑路/封号/宕机"不再是单点故障**。

