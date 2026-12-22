
### 三级档位闸门（`_gate_body`）

读写分离落到实现上就是「按工具要求的最低档位判定」，anon < read < write：

| 工具 | 最低档位 | 命名空间收窄 |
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

## 四、改造中踩到的坑（都要记住）

1. **ASGI 错误响应必须 `start` 与 `body` 成对发出**。重构时把两个 401 分支合并成一个，漏掉了 `http.response.body` 那次 send。结果是状态行发出、响应体为空：客户端读体时报 `IncompleteRead`，服务端日志报 `ASGI callable returned without completing response`，**而只看 HTTP 状态码的检查完全看不见**（`curl -w '%{http_code}'` 照样显示 401）。
   现在两个中间件统一走 `_send_error()`，start/body 只在一处成对发出，这类漏发结构上不可能再发生。
2. **令牌桶要钳住时间差为非负**。`now - last_ts` 一旦为负（时钟回拨），令牌数会被减成负数，把自己永久锁在门外。实现里 `elapsed = max(0, now - last_ts)`。
3. **配额要挂在「动作」上，不要挂在「入口」上**。两次都是同一个错：把限流绑在传输层而不是语义层 —— 于是 MCP 写入漏计、读账本被多计。凡是「同类动作因为走了不同入口而口径不同」，早晚会出这种洞。
4. **验证要看解析后的字段，不要 grep 响应体**。`search_knowledge` 的返回里会回显 `query` 字段，于是「在响应体里找标记」这条断言**永远为真**，「写入后能检索到」这回事其实从未被验证过。正确做法是解析 `hits[]`，核对 `hit.text` 含标记 **且** `hit.doc_id` 等于写入时返回的那个。
5. **正文过短会被静默丢掉**。入库切块器过滤 <30 字的片段，所以一段短文本会「文件写了、接口回 ok、但检索不到」。现在写入前就用 `MIN_WRITE_CHARS` 拒收并说明原因，且返回里带 `indexed` 布尔值 —— 不允许出现「看起来成功、其实白写」。

## 五、验证方式

- 单元测试：给 httpx / fastmcp / qdrant_client 打桩后 import `server.py`，直接驱动 `_credential` / `_match_token` / `_rl_check` / `_gate_body` 与两个中间件，共 66 项断言（含 ASGI 层 start/body 成对回归、写配额在 MCP 与 `/api` 两条路径上的一致性）。
- 生产实测（`127.0.0.1:8000` 回环）：
  - 已授权第 16 次转 429、未授权第 6 次转 429、未知路径段同样走严格桶、全新 IP 不受牵连；
  - 写配额用 `health().writes.writes_this_session` 这个服务端自报计数器观察 —— 验证「MCP 写入会扣」「`/api/recent` 不扣」时，发一条**过短的正文**即可：闸门会扣配额，入库环节会以 400 拒收，语料与向量库零残留；
