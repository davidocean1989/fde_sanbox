## 附录 G · 切换到 bge-m3 实录（2026-09-19）

### G.1 踩坑：硅基流动国内账号的 key 在境外站不认

同一串 key 打到两个站点的结果完全不同：

| 站点 | 结果 |
|------|------|
| `api.siliconflow.cn` | HTTP 200 ✅ |
| `api.siliconflow.com` | HTTP 401 `{"code":30014,"message":"Token is invalid."}` ❌ |

也就是说** Endpoint 要跟着账号注册地走，而不是跟着服务器所在地走**。
即便机器在硅谷，也只能打 `.cn`。实测硅谷 → 国内站单次请求约 **0.96s**（含建连），
走连接池后会更快；经公网（含 Cloudflare 绕行）一次完整检索实测 **2.3s**。

### G.2 为什么必须在换模型前就把库重建了

`EMBED_DIM` 从 512 → 1024，Qdrant 的 collection **维度不可变**，只能删库重建。
现在库里只有测试语料，代价是零；**等灌了几千条真实语料再换，就得全量重算 + 重新付费调用了**。

重建步骤：

```bash
docker run --rm --network rag_default -e QDRANT_URL=http://qdrant:6333 rag-mcp \
  python -c "from qdrant_client import QdrantClient; QdrantClient(url='http://qdrant:6333').delete_collection('kb')"
docker compose run --rm mcp python index_docs.py --init          # 重建 1024 维
docker compose run --rm mcp python index_docs.py --input ./docs   # 重新入库
```

### G.3 降级路径已真正落地（此前是空的）

方案 D.4 承诺的降级此前只有代码分支、没有数据支撑 —— `FALLBACK_COLLECTION` 为空时，
主 embedding 挂掉会直接抛异常。**现在是真双写**：

- `index_docs.py` 每批 payload 写两遍：主库用 bge-m3(1024)，降级库用本机 bge-small-zh(512)
- 两库的 point id 完全一致，所以 `doc_id / chunk_index` 可以对得上
- 加了维度自检：本地模型实际维度与 `LOCAL_EMBED_DIM` 不符时首次入库就直接报错，避免静默写入废库
- 实测：把 `embed_api` 替换成必抛异常的函数后，检索自动切到 `kb_local`，
  `degraded=true`，且返回的 top1 仍是正确文档（0.6534）

