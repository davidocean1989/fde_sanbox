## 0. 结论速览（先给答案，后面是理由）

| 问题 | 结论 |
|---|---|
| 买哪种云服务器 | **境外轻量服务器，香港优先、新加坡/东京次之**。推荐配置 **4 核 8G / 120GB SSD**。厂商首选腾讯云轻量（香港/新加坡）或阿里云轻量（香港），备选 Vultr 东京/新加坡 |
| RAG 框架 | **Dify（知识库管理） + Qdrant（向量库） + 自写 FastMCP Server（给 ChatGPT 用）** 三件套。想要文档解析质量极致再上 RAGFlow（需 16G 内存） |
| 怎么接进 ChatGPT | **远程 MCP Server（Streamable HTTP，路径 `/mcp`）**，注册为 ChatGPT 自定义连接器。只读工具可匿名运行（OpenAI 官方许可） |
| 网络安全 | **Cloudflare Tunnel** 出网建链 → 服务器 0 开放入站端口、源站 IP 永不暴露；叠加 WAF + 速率限制 + 读写分离 |
| 数据安全 | **3-2-1**：本机卷 + 厂商快照 + restic 加密增量到 Cloudflare R2 + 第二份到 Backblaze B2 + 本机 Mac 冷备 |
| 崩了怎么办 | 不靠"修"，靠**可重建**：全部 IaC（compose + bootstrap 脚本），新机器 15 分钟从 R2 恢复拉起 |
| 飞书同步 | 服务器 cron 增量推送：正文 → 飞书 Wiki，索引 → 飞书多维表格；失败告警走飞书群机器人 |

---

