但**"要填两次"不等于"要两条令牌"**。WorkBuddy 只是一个平台，两个配置文件填同一个值即可。设备级隔离的收益也站不住：真丢一台 Mac，那机器上还有 SSH 密钥、浏览器登录态这些更严重的东西，单独吊销一个只读检索令牌没多大意义，反而多一处维护。

最终：**三条令牌 —— ChatGPT / 豆包 / WorkBuddy**。MacBook 那台手动填 WorkBuddy 那条同样的值。

（已废弃的两条：通用令牌 86607b72、MacBook 令牌 77436de7，实测均返回 401。）

顺带修掉一个分片问题：单条令牌的 md 如果超过 CHUNK_CHARS，会被切成两片，值在第一片，而问「MacBook 要填什么」偏偏命中第二片——召回了片段却拿不到值。把这类文件压到 320 字以内，保证一片装下。

### ChatGPT 接入：路径内嵌令牌（2026-09-19 晚）

实测 ChatGPT 自定义连接器的身份验证下拉**只有 OAuth / 无身份验证 / 混合**，没有自定义 header 入口（此前查到的"支持 Custom header"说法不适用于当前版本）。

业界通行解法：**令牌嵌 URL 路径**。AuthMiddleware 扩展为三种凭据任选其一：

1. `Authorization: Bearer <令牌>`（WorkBuddy / 豆包继续用）
2. `X-Api-Key: <令牌>`
3. `/mcp/<令牌>` —— 校验通过后把路径重写回 `/mcp`、注入标准 Bearer 头再转给应用；路径带了东西但无效则直接 401，**不回落到 header**（避免"路径乱填 + header 正确"的含混状态）

ChatGPT 连接器填法：URL = `https://rag.hululugarden.com/mcp/<chatgpt令牌>`，身份验证选**无身份验证**。

验证结果：路径令牌 200 / 路径错令牌 401 / 裸 /mcp+header 200 / 无凭据 401 / 豆包 header 200，五场景全过，路径令牌端到端检索正常。

安全边界：完整 URL 等同于密钥（clawterminal 的文档说得很直白——"The URL is the credential"）。路径会进 Cloudflare 日志但那是自己的账号，可见范围与 header 无异；不进 CT 日志（CT 只记证书不含路径）。泄露时吊销那一条令牌即可。


### Kimi 接入结论（2026-09-20）：网页版接不了，只有开发者入口能接

调研结论（负结论也要记，省得下次再查一遍）：

**kimi.com 网页版对话没有 MCP 连接器入口。** 官方所有 MCP 文档都在 `kimi.com/code/docs/` 这条编程产品线下——Kimi Code CLI、Kimi Code for VS Code；另一处是开发者平台 `platform.kimi.com/playground`（官方只说明同步 ModelScope 托管的 MCP 服务，能否填自定义 URL 未证实）。消费者网页聊天只字未提 MCP。

能接的三个入口及可行性：

| 入口 | 远程 HTTP MCP | 自定义 header | 结论 |
|---|---|---|---|
| kimi.com 网页版 | — | — | **无入口，接不了** |
| Kimi Code CLI | ✅ `--transport http` | ✅ `--header "Authorization: Bearer …"` | 唯一明确可行的路，配置落 `~/.kimi/mcp.json` |
| Kimi Code for VS Code | ✅ http 类型 | 官方只提 OAuth，header 填法存疑 | 需实测 |
| Kimi Playground | 存疑 | 存疑 | 官方只讲同步 ModelScope 托管服务 |

