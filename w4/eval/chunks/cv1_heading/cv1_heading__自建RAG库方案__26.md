## D.1 为什么 Dify 在 2C4G 上出局

不是"体验差一点"，是**结构上装不下**：

- 新版 Dify 的 `docker-compose.yaml` 是 **7 个核心服务 + 8 个依赖组件**（api、api_websocket、worker、worker_beat、web、plugin_daemon、agent_backend + weaviate、postgres、redis、nginx、ssrf_proxy、agent_ssrf_proxy、sandbox、local_sandbox）
- 官方文档最低要求写的就是 2C4G，但社区实测**容器全起来常驻 2.5–3.5 GB**，API 服务和 PostgreSQL 是大头，**索引文档时还会突然冲高**
- 你的库还要跑 embedding。bge-m3 光模型加载就要 2GB+，塞进 4GB 只剩 swapping

结论：**4GB 是 Dify 的底线，不是舒服线**。同一台机器上再加 embedding 模型，必 OOM，而且 OOM Killer 优先杀的往往是 worker——表现就是"索引到一半静默失败"，这种故障最难排查。

> 顺带排除另一个诱惑：AnythingLLM 内存很轻（~700MB），但它的 MCP 是**作为客户端去连别人的 MCP 服务**，Docker 版根本不对外暴露 MCP Server 端点。喂不进 ChatGPT，直接出局。

