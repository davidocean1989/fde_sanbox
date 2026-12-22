CLI 配法（官方示例格式）：

```bash
kimi mcp add --transport http personal-rag https://rag.hululugarden.com/mcp \
  --header "Authorization: Bearer <kimi令牌>"
# 等价于 ~/.kimi/mcp.json：
# {"mcpServers":{"personal-rag":{"url":"https://rag.hululugarden.com/mcp",
#   "headers":{"Authorization":"Bearer <kimi令牌>"}}}}
```

注意一个易错点：HTTP 模式必须走 headers，**不能写进 env**（env 只对 stdio 子进程生效，写进去会 401）。

已按"一平台一令牌"给 Kimi 发了第四条令牌（19c71a44…），服务端四令牌全部验证 200。
