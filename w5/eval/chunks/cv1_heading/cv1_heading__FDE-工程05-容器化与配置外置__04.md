## 两个必踩的坑
1. **`depends_on` 必须配 `condition: service_healthy`**。只写 `depends_on: [qdrant]` 只等容器「启动」，不等它「可用」，第一次跑 API 会崩，你会以为是代码 bug 查两小时。
2. **healthcheck 要真的写**：qdrant 用 `bash -c ':> /dev/tcp/127.0.0.1/6333'`，postgres 用 `pg_isready`。

