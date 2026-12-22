└── .env.example         # embedding 配置
```

`server.py` 与 `index_docs.py` 均已通过 Python 语法校验。上机后第一步先跑：

```bash
docker compose up -d qdrant
docker compose run --rm mcp python index_docs.py --init
docker compose run --rm mcp python index_docs.py --dry-run --input ./docs   # 看规模
```

---

# 附录 E · 与 AnythingLLM 方案的对比（2026-09-18）

ChatGPT 给了一个基于 AnythingLLM 的方案。这里做一次不带立场的对比。

## E.1 先纠正我上一轮的一句话

上一轮我说「AnythingLLM 出局」，**这个说法不准确，收回**。

准确的事实是：

- AnythingLLM **本体不直接提供远程 MCP Server**。官方文档（mcp-compatibility/docker）写得很清楚：Docker 版支持的是「加载别人的 MCP Server 作为工具」，自身不对外暴露 MCP 端点
- 但是社区有**第三方桥接服务**（`anythingllm-mcp-server`，推荐用 `@telekosmos/anythingllm-mcp-server` 这个 fork，上游包有 bug），它把 AnythingLLM 的 REST API 包装成 MCP tools，**支持 stdio / HTTP-SSE / Streamable HTTP**，端点 `/mcp`

所以「AnythingLLM + 桥接」是一条**能跑通的真实方案**，不是伪方案。前提是接受多挂一个非官方组件。

## E.2 客观对比

| 维度 | A · 自写 FastMCP + Qdrant | B · AnythingLLM + 桥接 |
|---|---|---|
| 常驻内存 | **~1.0 GB** | ~1.5 GB（官方建议 4 GB） |
| 调用跳数 | 3 跳 | 4 跳（多一个桥接进程） |
| 官方维护 | 自己维护 200 行 | MCP 桥接方是第三方 fork |
| **返回什么** | **原文片段，ChatGPT 推理** | 默认 chat 模式返回已生成的答案 |
| 文档格式 | md / txt / PDF / DOCX（不含扫描件） | **PDF / DOCX / PPT / 网页 / 字幕** |
| 管理界面 | 无（CLI + Qdrant Dashboard） | **有完整网页 UI** |
| 网页内聊天 | 无 | **有，可直接跟知识库对话** |
| 检索可定制 | **完全可控**（混合检索、重排、命名空间） | 黑盒，配置项有限 |
