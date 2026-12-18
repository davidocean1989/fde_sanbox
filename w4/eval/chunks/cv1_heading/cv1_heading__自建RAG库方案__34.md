## E.1 先纠正我上一轮的一句话

上一轮我说「AnythingLLM 出局」，**这个说法不准确，收回**。

准确的事实是：

- AnythingLLM **本体不直接提供远程 MCP Server**。官方文档（mcp-compatibility/docker）写得很清楚：Docker 版支持的是「加载别人的 MCP Server 作为工具」，自身不对外暴露 MCP 端点
- 但是社区有**第三方桥接服务**（`anythingllm-mcp-server`，推荐用 `@telekosmos/anythingllm-mcp-server` 这个 fork，上游包有 bug），它把 AnythingLLM 的 REST API 包装成 MCP tools，**支持 stdio / HTTP-SSE / Streamable HTTP**，端点 `/mcp`

所以「AnythingLLM + 桥接」是一条**能跑通的真实方案**，不是伪方案。前提是接受多挂一个非官方组件。

