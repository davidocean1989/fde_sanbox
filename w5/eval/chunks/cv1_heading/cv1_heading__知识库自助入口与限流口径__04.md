|---|---|---|
| `search_knowledge` / `fetch_document` | anon | 仅 `ANON_NAMESPACES`（默认 `public`） |
| `health` | anon | — |
| `search_personal` / `list_recent_writes` | read | — |
| `submit_knowledge` / `withdraw_knowledge` | write | 写入类会被网关**注入** `source` |

**fail-closed**：没登记在 `_TOOL_TIER` 里的工具对**所有人** 403。以后新增工具忘了登记，后果是「新工具暂时没人能用」，而不是「悄悄对匿名开放」—— 错的方向必须是安全那侧。

**为什么闸门必须在协议层（中间件）而不是工具函数里**：MCP 工具签名里没有「调用者身份」这个参数。工具函数内部的 `if not authed:` 拿不到凭据，中间件才是唯一能看到令牌的地方。

### 两个必须注意的实现细节

1. **桶的选择必须校验真令牌，不能只看"请求里有没有东西"**。早期隐患：只要路径里带了段（如 `/mcp/任意串`）就被当作已授权，攻击者随手加个路径段即可从 5 次/分升到 60 次/分。现在限流与鉴权**共用** `_credential()`（取候选令牌）与 `_match_token()`（校验），单一实现、口径不会分叉。
2. **客户端 IP 必须取 `CF-Connecting-IP`**。请求经 Cloudflare Tunnel 进来，socket 对端必然是 `cloudflared` 本机；用对端 IP 会让所有请求算成同一个 IP，限流直接失效。

### 状态表必须定期清理

公网端点被扫描时，按 IP 建的状态（令牌桶、封禁名单）会无限增长。实现里每 300 秒清扫一次超期条目，并设 `RL_MAX_TRACKED=20000` 容量上限（触顶时重置而非撑爆内存）。

