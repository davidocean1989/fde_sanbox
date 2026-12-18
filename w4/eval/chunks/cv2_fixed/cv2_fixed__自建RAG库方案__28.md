1. **只在添加它的那台电脑上生效**，不会同步到其它电脑或手机。
2. 豆包此前的问题不在鉴权——它能握手、能列出工具，但会拒绝调用 `search_knowledge` 并谎报"查到 0 条"。加 header 只解决认证，不解决这个调用意愿问题。

### 再改：一接入点一令牌（2026-09-19 二次调整）

用户指出「通用令牌」没有道理——ChatGPT 当时还没配置，正好每个平台发一条。于是彻底拆开，**旧的通用令牌（86607b72…）已作废**：

| 接入点 | 状态 |
|---|---|
| ChatGPT 自定义连接器 | 新令牌，待首次配置时使用 |
| 豆包自定义连接器 | 新令牌 |
| WorkBuddy · Mac mini | 已写入 `~/.workbuddy/mcp.json` |
| WorkBuddy · MacBook | 待在那台机器上手动配 |

配置写在 `/srv/rag/.env` 的 `ACCESS_TOKENS`（逗号分隔），**上方注释标明每条对应哪个接入点**——否则一个月后面对四个 64 位十六进制串，根本分不清该删哪个。

### 踩到的坑：一个 chunk 里挤多条密钥，会召回错的令牌

拆完之后实测发现严重问题：问「ChatGPT 的令牌」，召回来的却是 WorkBuddy 的。原因很直白——700 字的 chunk 把两条令牌切进了同一片，**问 A 召回 B，拿到错的令牌比查不到更糟**。

试过改措辞（加互斥声明、把「四条」改成「多条」、用「笔记本/台式机」替代机型名），效果时好时坏，是在局部极小值里打转。

最后用了结构解法，两步：

1. **一条令牌一个文件**。`rag-token-chatgpt.md` / `rag-token-doubao.md` / `rag-token-wb-mini.md` / `rag-token-wb-macbook.md`，主文件只留规则说明和指针。这样每个 chunk 天然只含一条令牌，不可能召回错的。
2. **凭证类文档用小分片**。`CHUNK_CHARS` 改为可配（默认 700），入 secrets 时用 `CHUNK_CHARS=320`。

改完 6 条凭据全对（ChatGPT / 豆包 / Mac mini / MacBook / GitHub / 硅基流动）。

### 重建 secrets 索引的固定动作

分片参数变了，**旧的 point id 不会自动消失**（id 是 `uuid5(ns|doc_id|chunk_index)`，切片数一变就对不上）。必须先按 namespace 清空再入：

```bash
# 1. 清空（两个 collection：主库 + 降级库）
docker compose run --rm -T --entrypoint python mcp - <<'PY'
import httpx
for col in ("kb", "kb_local"):
    httpx.post(f"http://qdrant:6333/collections/{col}/points/delete?wait=true",
               json={"filter": {"must": [{"key": "namespace", "match": {"value": "secrets"}}]}}, timeout=30)
