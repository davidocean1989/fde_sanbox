
### WorkBuddy（HTTP + header）
`~/.workbuddy/mcp.json`：
```json
{
  "mcpServers": {
    "personal-rag": {
      "type": "http",
      "url": "https://rag.hululugarden.com/mcp",
      "headers": { "Authorization": "Bearer <令牌>" }
    }
  }
}
```

### Kimi（只有 CLI 接得了）
`kimi mcp add --transport http personal-rag https://rag.hululugarden.com/mcp --header "Authorization: Bearer <令牌>"`
（网页版 kimi.com 没有 MCP 入口，接不了。）

### 扣子 / Coze
接不了（不支持自定义 MCP 端点）。别在它身上花时间。

---

## 三、提示词模板（可直接复制）

### 模板 A｜平台级「自定义指令 / 系统提示」（一次粘贴，长期生效）★推荐
> 我有一个自建的个人知识库，已作为 MCP 工具接给你（工具名 `search_knowledge`、`fetch_document`、`search_personal`、`health`）。
>
> 凡涉及我的个人信息、服务器配置、项目记录、技术方案、历史决策的问题，**先调用 `search_knowledge` 检索，再基于检索结果回答**；不要凭记忆或常识编造我的环境细节。检索不到就直说「知识库里没有」，不要脑补。
>
> 检索时命名空间这样选：通用知识与方案用 `public`（默认）；个人事务用 `personal`；涉及服务器接入方式、密钥/令牌位置、部署结构用 `secrets`。先用 `search_knowledge` 拿到 `doc_id`，需要全文时再用 `fetch_document`。
>
> 回答时请**标注来源**（doc_id 或条目标题）。一次对话里请合并检索意图，避免对同一问题反复重试——服务有配额（稳态 60 次/分钟），超限会返回 429。
>
> 不要在回答里输出任何令牌、密钥的完整值；只说它「在哪个条目里能查到」。

### 模板 B｜单次提问（临时用，豆包尤其需要）
> 请调用知识库工具 `search_knowledge`，`query="<你的问题关键词>"`、`namespace="public"`、`top_k=5`，然后**基于返回的原文片段**回答我：<你的问题>。必须真的调用工具，不要凭记忆回答；如果调用失败或返回 0 条，请把实际的 HTTP 状态码或错误信息告诉我，不要编造结果。

