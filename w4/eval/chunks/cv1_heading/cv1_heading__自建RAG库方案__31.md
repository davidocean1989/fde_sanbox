## D.6 你失去了什么，怎么补

放弃 Dify 换来自写栈，代价是**没有可视化管理界面**。补偿方式：

- **Qdrant 自带 Web UI**：`http://127.0.0.1:6333/dashboard`，能看到 collection、片段数、直接跑查询。**只在 Tailscale 内访问，不要走公网**
- **`health` 工具**：已在 MCP Server 里，ChatGPT 或监控脚本可直接问库里有多少片段
- **入库全靠 CLI**：`index_docs.py --dry-run` 先看会切成多少块，确认无误再落库

说实话，这个代价没想象中大——知识库建成后，日常操作就是"扔文档进去"和"在 ChatGPT 里问"，UI 的边际价值很低。

