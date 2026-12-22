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

代价：入库多花一点 CPU、多一份向量存储（10MB 级别）。

### G.4 换到 API embedding 后的实测收益

| 项目 | 本地模型 | 走 API |
|------|---------|-------|
| rag-mcp 容器内存 | 264 MiB | **113.5 MiB** |
| 整机可用内存 | 2.7 GiB | **2.9 GiB** |

embedding 外移省下约 150MB 常驻内存，检索质量还升了一档（bge-small → bge-m3）。
这两样同时到手，正是当初选择「本机不跑模型」的全部理由。

### G.5 当前服务器状态

- collection `kb`（1024 维）与 `kb_local`（512 维）各 3 个点，均为测试语料 → 待灌真实语料
- 公网仍走 quick tunnel，`https://adaptation-metres-result-knight.trycloudflare.com/mcp`；
  正式隧道仍待 `cloudflared tunnel login`（域名定为 `rag.hululugarden.com`）
- 环境变量在 `/srv/rag/.env`（明文存 key，文件权限建议收紧为 600）

---

## 附录 H · 正式隧道上线（2026-09-19 14:02）
