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

