## 重试三坑（tenacity）
1. **重试了不该重试的**：429 和 5xx 该重试，400/401 重试一万次也没用，只会放大故障。
2. **没有退避**：固定间隔重试会把上游打得更死，用指数退避。
3. **流式接口重试会重复输出**：已经吐给用户的内容收不回来，流式重试只能在「还没吐第一个 token」时做。

标准写法：`stop_after_attempt(3)` + `wait_exponential(multiplier=0.5, max=8)` + `retry_if_exception_type((httpx.TimeoutException, httpx.ConnectError))` + `reraise=True`。

