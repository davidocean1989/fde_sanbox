## 3. 组件选型

### 3.1 核心三件套（推荐）

| 层 | 选型 | 理由 |
|---|---|---|
| 知识库管理 / 摄取 | **Dify**（开源，v1.6+） | 中文生态最好，Web UI 上传/分段/预览/重建索引，支持 PDF/DOCX/Markdown/表格，可换 embedding 模型；社区活跃 |
| 向量库 | **Qdrant** | 内存效率最高（标量/二值量化，10 万段落在 2G 内存内跑得动），payload 过滤可做命名空间/标签权限，快照（snapshot）机制天然适合备份 |
| ChatGPT 接入 | **FastMCP 自写 MCP Server**（Python，约 150 行） | 直连 Qdrant，返回"纯检索结果"，不被 Dify 的 Agent 流程干扰；延迟最低、可控性最强 |

> Dify 自带的 MCP 发布也能用（v1.6+ 原生支持，SSE 与 Streamable HTTP 两种端点），但那是把"整个应用"变成工具——返回的是 Dify 生成好的答案。想让 GPT 当大脑，就自己写检索型 MCP。两者可以并存：Dify 的 MCP 给别的客户端用，自写的给 ChatGPT 用。

### 3.2 Embedding 模型

- **中文首选 `BAAI/bge-m3`**（1024 维、8k 上下文、多语言、中英混排表现最好）。
  - 本地跑：CPU 可用（8G 内存的机器能跑，批量约 30–80 段/秒）；有 GPU 更好。
  - 走 API：硅基流动 SiliconFlow 的 `BAAI/bge-m3` 有免费额度；境外服务器也可直接用 OpenAI `text-embedding-3-large`。
- 省资源方案：`bge-small-zh-v1.5`（512 维）+ Qdrant 二值量化，内存占用降一个数量级。
- ⚠️ **一旦选定不要轻易更换**：换 embedding 模型 = 全库重新向量化。把模型名写进配置并备份。

### 3.3 什么时候上 RAGFlow

RAGFlow 的文档解析（版面分析、OCR、复杂表格、公式）明显强于 Dify 默认解析器。但它的 docker-compose 含 ES + MySQL + MinIO + Redis，**官方建议 4 核 / 16G / 50G+**。

- 你的资料以 PDF 扫描件、财报表格、论文为主 → 上 RAGFlow，配 4C16G。
- 以 Markdown / 网页 / 纯文本 / 普通 PDF 为主 → Dify 足够，4C8G 即可。

---

