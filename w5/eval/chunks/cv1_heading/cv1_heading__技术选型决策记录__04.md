## 交付了什么

`docker/` 目录，可直接上机：

- `docker-compose.yml` —— 三服务，均带内存硬上限（Qdrant 512m 且禁 swap，让它 OOM 重启好过拖垮整机）
- `server.py` —— `search_knowledge` / `search_personal` / `fetch_document` / `health`，含自动降级
- `index_docs.py` —— md 目录或 jsonl → 分块 → 入库，**幂等**（point id 由 doc_id+chunk 决定，重跑是覆盖不是追加）
- `Dockerfile` / `requirements.txt` / `.env.example`

Python 语法和 YAML 都校验过了。上机第一步：`--init` 建库 → `--dry-run` 看会切成多少块 → 再落库。

