> 顺带排除另一个诱惑：AnythingLLM 内存很轻（~700MB），但它的 MCP 是**作为客户端去连别人的 MCP 服务**，Docker 版根本不对外暴露 MCP Server 端点。喂不进 ChatGPT，直接出局。

## D.2 推荐路线

| 组件 | 选型 | 常驻内存 | 说明 |
|---|---|---|---|
| 向量库 | Qdrant（单容器） | 512 MB（硬限） | 有 Web UI 便于排错，小内存可调，生态成熟 |
| 检索服务 | 自写 FastMCP（Python） | ~180 MB | 只读两个工具，代码约 200 行 |
| Embedding | **外部 API 为主** | 0 MB | 硅基流动 BAAI/bge-m3 目前标价免费 |
| 降级库 | 本地 fastembed 小模型 | 按需 200 MB | 仅在主 API 挂掉时懒加载，见 D.4 |
| 入口 | Cloudflare Tunnel | ~60 MB | 0 入站端口 |

**常驻合计约 1.0 GB，余量 2.5 GB。** 比 Dify 方案省了 2GB 以上，而且省下的这 2GB 正是给"知识库慢慢变大"用的。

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
