## 一、两条路径：首次接入 vs 日常使用

| 场景 | 要不要动手配置 | 做什么 |
|---|---|---|
| **首次接入某平台** | ✅ 要配一次连接器 | 从金库/本机 `mcp.json` 取该平台令牌 → 按第二节填进平台 |
| **日常使用** | ❌ 不用 | 只要在对话里用第三节的提示词；工具已在手边 |

令牌按平台**一条一平台**，可单独吊销（怀疑某条泄露 → 从服务器 `.env` 的 `ACCESS_TOKENS` 删掉那一条并重建 mcp 容器，其它平台不受影响）。

**令牌从哪来**（按方便程度排序）：
1. 本机 `~/.workbuddy/mcp.json` 里的 `personal-rag` 项（WorkBuddy 用）；
2. 金库 `dotcfg-snapshot` → 解出 `_src/corpus-secrets/rag-token-chatgpt.md` / `-doubao.md` / `-kimi.md`（换新电脑后走这条）；
3. 已连上知识库的 AI，检索 `secrets` 命名空间里的「RAG 知识库访问令牌」条目。

---

