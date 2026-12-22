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
            "updated_at": p["payload"].get("updated_at", ""),
            "score": round(p["score"], 4),
            "doc_id": p["payload"].get("doc_id", ""),
        }
        for p in r.json()["result"]
    ]

@mcp.tool()
async def fetch_document(doc_id: str, max_chars: int = 20000) -> dict:
    """按 doc_id 取回完整文档内容（截断到 max_chars）。"""
    async with httpx.AsyncClient(timeout=30) as c:
        r = await c.post(f"{QDRANT}/collections/{COLLECTION}/points/scroll", json={
            "filter": {"must": [{"key": "doc_id", "match": {"value": doc_id}}]},
            "limit": 500, "with_payload": True,
        })
        r.raise_for_status()
    pts = sorted(r.json()["result"]["points"], key=lambda p: p["payload"].get("chunk_index", 0))
