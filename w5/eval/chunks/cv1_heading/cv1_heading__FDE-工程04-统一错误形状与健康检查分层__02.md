## 统一错误形状
自定义 `AppError` 基类 + 全局异常处理器，所有错误统一返回：
```json
{"error": {"code": "...", "message": "...", "detail": {}}}
```
错误必须被记录（`log.error` 带 code/msg/path/detail），否则线上永远查不到。

