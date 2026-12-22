## 新手最常犯的三个接口设计错误
1. 只有一个 `/health`。
2. 错误返回 `200 + {"code": -1}`。HTTP 状态码是给机器看的，业务码是给人看的，两个都要对。
3. 同步阻塞调用混进 async 函数。`requests.get()`、`time.sleep()`、本地大模型推理会把事件循环卡死 —— 要么用 `httpx.AsyncClient`，要么套 `run_in_threadpool`。

