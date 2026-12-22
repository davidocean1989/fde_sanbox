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
        r.raise_for_status()
        return r.json()["data"][0]["embedding"]

@mcp.tool()
async def search_knowledge(query: str, top_k: int = 8, namespace: str = "default") -> list[dict]:
    """从个人知识库检索相关片段。返回原文片段、标题、来源链接、更新时间和相关度。
    不要编造，检索结果为空就明确告诉用户没找到。"""
    if namespace not in ALLOWED_NS:
        return [{"error": "namespace not allowed"}]
    vec = await embed(query)
    async with httpx.AsyncClient(timeout=30) as c:
        r = await c.post(f"{QDRANT}/collections/{COLLECTION}/points/search", json={
            "vector": vec,
            "limit": top_k,
            "with_payload": True,
            "filter": {"must": [{"key": "namespace", "match": {"value": namespace}}]},
        })
        r.raise_for_status()
    return [
        {
            "text": p["payload"]["text"],
            "title": p["payload"].get("title", ""),
            "url": p["payload"].get("url", ""),
