## 6. 数据安全与多地备份（重点）

### 6.1 3-2-1 落地为"4 份"

| # | 位置 | 形式 | 频率 | 作用 |
|---|---|---|---|---|
| ① | 服务器本机 | Docker volumes（Qdrant / Postgres / 原始文件） | 实时 | 热数据 |
| ② | 云厂商快照 | 整机快照 | 每周 1 次，保留 4 份 | 机器/系统级故障秒回滚（同地域，**不算异地**） |
| ③ | **Cloudflare R2** | restic 加密增量仓库 | 每 6 小时（数据）+ 每天（全量元数据） | **异地主备份**。$0.015/GB·月，**出网免费** |
| ④ | **Backblaze B2** | restic 第二个仓库（`rclone` 或 restic 原生 S3 后端） | 每天 | **第二厂商异地**，防 R2/Cloudflare 单点。约 $0.006/GB·月，且与 Cloudflare 有 Bandwidth Alliance，出网免费 |
| ⑤ | 你的 Mac | 每周一次 `rclone copy` 拉取导出包 | 每周 | 本地冷备，防"账号被封/欠费"这种最坏情况 |

### 6.2 备份什么（按恢复优先级）

1. **原始文档**（最高价值，不可再生）—— 必须备份
2. **Qdrant snapshot**（`POST /collections/{name}/snapshots`）—— 不备份也能从原始文档重建，但重新 embedding 要时间和钱
3. **Postgres / Dify 元数据** —— `pg_dump`
4. **配置文件**：`docker-compose.yml`、`.env`（加密）、`cloudflared` 的 `config.yml` 与 tunnel 凭据、Caddy/Nginx 配置
5. **Embedding 模型缓存** —— 可不备（能重新下载），但记下模型名与版本

### 6.3 备份工具与加密

```bash
# restic：自带 AES-256 加密 + 全局去重 + 增量，跨存储后端一致
export RESTIC_REPOSITORY=s3:https://<account>.r2.cloudflarestorage.com/rag-backup
export RESTIC_PASSWORD='<从 1Password 取>'

# 初始化
restic init

# 备份（先停写或先做 Qdrant snapshot，保证一致性）
restic backup /srv/rag --tag auto --exclude='*.log'

# 保留策略：7 天/4 周/6 月
restic forget --keep-hourly 24 --keep-daily 7 --keep-weekly 4 --keep-monthly 6 --prune

# 校验（异地机每天跑一次，这是"备份真的能恢复"的唯一证明）
restic check --read-data-subset=5%
```

