---
title: FDE-工程06-结构化日志与重试三坑
tags: [fde, 工程, 日志, 重试, structlog, 原子知识点]
updated_at: 2026-11-04
source: workbuddy
---

## 一句话
客户说「刚才答得不对」，你翻日志只有一行 `INFO: 200 OK` —— 这就是「出错查不到」的死法。

## 结构化日志
`structlog` + `contextvars`：把 `request_id` 绑进上下文，一次请求的所有日志自动带上。
- 开发看彩色，生产输出 JSON 给日志系统（`JSONRenderer`）
- 中间件生成 `request_id`（优先读 `x-request-id` 头），写回响应头
- 日志长这样：`{"event":"search_done","request_id":"a1b2c3d4","hits":8,"took_ms":142,"level":"info","timestamp":"..."}`

## 重试三坑（tenacity）
1. **重试了不该重试的**：429 和 5xx 该重试，400/401 重试一万次也没用，只会放大故障。
2. **没有退避**：固定间隔重试会把上游打得更死，用指数退避。
3. **流式接口重试会重复输出**：已经吐给用户的内容收不回来，流式重试只能在「还没吐第一个 token」时做。

标准写法：`stop_after_attempt(3)` + `wait_exponential(multiplier=0.5, max=8)` + `retry_if_exception_type((httpx.TimeoutException, httpx.ConnectError))` + `reraise=True`。

## 出处
《FDE-12周转型教程》1.10；《FDE-12周逐日执行手册-融合版》W1 补丁
