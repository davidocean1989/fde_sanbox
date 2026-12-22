## 结构化日志
`structlog` + `contextvars`：把 `request_id` 绑进上下文，一次请求的所有日志自动带上。
- 开发看彩色，生产输出 JSON 给日志系统（`JSONRenderer`）
- 中间件生成 `request_id`（优先读 `x-request-id` 头），写回响应头
- 日志长这样：`{"event":"search_done","request_id":"a1b2c3d4","hits":8,"took_ms":142,"level":"info","timestamp":"..."}`

