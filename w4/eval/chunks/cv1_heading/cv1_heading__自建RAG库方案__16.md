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
    body = "\n\n".join(p["payload"]["text"] for p in pts)
    return {"doc_id": doc_id, "title": pts[0]["payload"].get("title", "") if pts else "",
            "content": body[:max_chars], "truncated": len(body) > max_chars}

if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="127.0.0.1", port=8000, path="/mcp")
```

要点：
- 只监听 `127.0.0.1`，公网访问完全交给 cloudflared。
- `ALLOWED_NS` 白名单兜底，防止通过参数越权访问私有命名空间。
- **没有任何写/删工具** —— 这是整个安全模型的基石。
- 注册到 ChatGPT：设置 → 连接器 → 开发者模式 → 新建 → URL 填 `https://mcp.yourdomain.com/mcp`。

