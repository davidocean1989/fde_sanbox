---
title: 大批量入库被 OOM 杀掉（退出码 137）的排查与解法
tags: [rag, docker, oom, 入库]
updated_at: 2026-10-04
---

## 一句话检索句
docker compose run 入库语料时容器被 OOM 杀掉、退出码 137 不报错，怎么解决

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

## 依据与数据
- 症状：入库 41 个片段时进程被杀，退出码 **137**，日志**静默截断、不报任何错误**——这一条最坑，不看退出码会以为只是输出没打完。
- QDRANT_URL 不在 `.env` 里（它写在 compose 的 environment 段），所以单独 `docker run` 时必须显式传 `-e QDRANT_URL=http://qdrant:6333`，否则连不上向量库。
- 成功标志只有一行：`完成。共 N 个片段进入命名空间 xxx`。

## 适用边界
- 小批量（几个片段）走 `docker compose run` 通常不会触发，所以这个坑不会在早期暴露。
- 入库后必须按命名空间数点数核对（Qdrant `points/count` 带 namespace 过滤），别只看那行日志。
- 若将来放大 compose 的内存上限，这条就要重新验证。
