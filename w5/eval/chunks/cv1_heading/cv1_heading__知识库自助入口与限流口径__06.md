## 五、验证方式

- 单元测试：给 httpx / fastmcp / qdrant_client 打桩后 import `server.py`，直接驱动 `_credential` / `_match_token` / `_rl_check` / `_gate_body` 与两个中间件，共 66 项断言（含 ASGI 层 start/body 成对回归、写配额在 MCP 与 `/api` 两条路径上的一致性）。
- 生产实测（`127.0.0.1:8000` 回环）：
  - 已授权第 16 次转 429、未授权第 6 次转 429、未知路径段同样走严格桶、全新 IP 不受牵连；
  - 写配额用 `health().writes.writes_this_session` 这个服务端自报计数器观察 —— 验证「MCP 写入会扣」「`/api/recent` 不扣」时，发一条**过短的正文**即可：闸门会扣配额，入库环节会以 400 拒收，语料与向量库零残留；
  - 完整往返：写入 → 立刻可检索（解析 `hits`）→ 撤回 → 确认检索不到、宿主文件已删。
- 字节级检查：原始 socket 抓 401 响应，确认 `content-length` 与实收字节一致。

