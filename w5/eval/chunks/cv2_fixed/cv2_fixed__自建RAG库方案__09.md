7. 在 ChatGPT 里实际用一周，记录"检索不准"的案例，回头调分段策略

**第 3 周 · 安全与备份**
8. Cloudflare WAF / 速率限制 / 自定义规则
9. restic → R2 + B2，定时任务 + 校验
10. bootstrap.sh 写进私有 Git，做第一次恢复演练

**第 4 周 · 飞书同步**
11. 建飞书自建应用与知识空间、多维表格
12. 增量同步脚本 + cron + 告警
13.（可选）反向同步：飞书笔记 → 向量库

---

## 10. 需要你拍板的几个点

1. **服务器**：腾讯云香港 4C8G / 阿里云香港 4C8G / Vultr 东京 —— 主要看你是否在意中文后台与支付宝，以及是否想要"按小时随时重建"的灵活性。
2. **RAG 框架**：Dify（省事、有 UI）还是 RAGFlow（解析质量高、要 16G 内存）。取决于你的资料是不是大量扫描件/复杂表格。
3. **飞书落地形态**：只要"索引进多维表格"，还是"正文也同步进 Wiki"。
4. **资料敏感度**：库里会不会有机密/个人信息？这决定要不要做命名空间隔离和脱敏。

---

## 附录 A · MCP Server 最小骨架（Python / FastMCP）

```python
# server.py —— 只读检索，给 ChatGPT 用
import os, httpx
from mcp.server.fastmcp import FastMCP

QDRANT = os.environ["QDRANT_URL"]          # http://127.0.0.1:6333
COLLECTION = os.environ.get("COLLECTION", "rag_default")
EMBED_URL = os.environ["EMBED_URL"]        # 本地 bge-m3 或 API
ALLOWED_NS = {"default", "public"}         # 白名单：不暴露私有命名空间

mcp = FastMCP("my-rag", stateless_http=True)

async def embed(text: str) -> list[float]:
    async with httpx.AsyncClient(timeout=30) as c:
        r = await c.post(EMBED_URL, json={"input": text})
