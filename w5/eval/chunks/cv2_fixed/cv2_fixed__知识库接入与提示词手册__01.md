# 知识库接入与提示词手册

> 端点：`https://rag.hululugarden.com/mcp`（MCP，只读）
> 写给「人」看：怎么把新 AI 平台接进来、怎么开口问。
> 写给「AI」看的那一页是 <https://rag.hululugarden.com/start.md>。
> **本文件不含任何令牌**——令牌在各平台自己的配置里，源头在金库的 `rag-token-<平台>.md`。

---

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

## 二、各平台接入形状（照抄即可）

### ChatGPT（自定义连接器，令牌放 URL 路径）
1. 设置 → 连接器 → 新建自定义连接器；
2. URL 填：`https://rag.hululugarden.com/mcp/<该平台令牌>`；
3. 身份验证选**无身份验证**（ChatGPT 界面没有自定义 header 入口，服务端认路径里的令牌并自动还原成标准 Bearer）；
4. 保存后工具列表应能看到 `search_knowledge` / `search_personal` / `fetch_document` / `health`。

> 这个 URL 等同于密钥本身：不要贴进聊天、不要截图外发。

### 豆包（电脑版，自定义 Headers）
技能·连接器·伙伴 → 连接器 → 新建自定义连接器 → 传输类型 **HTTP**，URL 填 `https://rag.hululugarden.com/mcp`，自定义 Headers 加：
`Authorization: Bearer <该平台令牌>`

⚠️ 两个已知脾气：① 只在添加它的那台电脑生效，不同步手机；② 曾出现「能列出工具却拒绝调用 `search_knowledge`、还谎报 0 条」——那是**调用意愿**问题，不是鉴权问题，用第三节模板 B 明确命令它调用即可。
