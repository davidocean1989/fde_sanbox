## 结论
compose 里给 mcp 服务设了 **384MB 内存硬上限**，而 `docker compose run` 起的临时容器会**继承**这个上限，所以大批量入库（几十个片段以上）必被 SIGKILL。

改用独立的一次性容器，并显式把内存抬到 1.2GB：

```bash
docker run --rm --network rag_default --memory=1200m \
  -v /srv/rag:/app --env-file /srv/rag/.env \
  -e QDRANT_URL=http://qdrant:6333 --entrypoint python rag-mcp:latest \
  index_docs.py --input /app/corpus/<目录> --namespace public
```

`-v /srv/rag:/app` 挂载还有个附带好处：改本机脚本后不用 `docker compose build` 重建镜像，直接生效。

