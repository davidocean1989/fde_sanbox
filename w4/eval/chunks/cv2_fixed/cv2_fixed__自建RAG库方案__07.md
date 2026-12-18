**密钥管理**：restic 仓库密码 + R2/B2 的 access key + 飞书应用 secret，全部放 1Password；再打印一份纸质放家里。忘记 restic 密码 = 备份全废，这是唯一真正的单点。

### 6.4 比备份更重要的事：可重建性

你说"服务器会有崩的可能"——真正的安全感不来自备份，来自**"我知道 15 分钟能重建一台"**。

做法：
- 把所有部署写成代码（`docker-compose.yml` + `bootstrap.sh` + `Makefile`），放**私有 Git 仓库**（GitHub Private 或 CNB）
- `bootstrap.sh` 内容：装 docker → 装 cloudflared → 恢复 tunnel 凭据 → 从 R2 `restic restore` → `docker compose up -d` → 健康检查
- **每季度真做一次恢复演练**（新开一台按小时计费的机器跑一遍），演练完销毁。没演练过的备份等于没有备份。
- 用 Vim 记一份 `RUNBOOK.md`：崩了怎么办，一步一步写清楚。

### 6.5 崩了之后的检测与告警

- [ ] `docker compose` 所有服务 `restart: unless-stopped`
- [ ] `cloudflared` 用 systemd 托管，`Restart=always`
- [ ] **Uptime Kuma**（自建，可放在另一台便宜机上）探测 MCP 端点 + 飞书同步任务心跳
- [ ] 告警 → **飞书群机器人 Webhook**（你自己天天看飞书，这是触达率最高的通道）
- [ ] 备份失败也要告警——静默失败的备份最危险

---

## 7. 飞书定时同步

### 7.1 同步什么、怎么组织

飞书作为**可读副本 + 协作/检索入口**，不作为真相源（真相源永远是服务器 + R2）。

| 内容 | 落到飞书哪里 | 说明 |
|---|---|---|
| 文档正文 | 飞书知识库（Wiki）节点 | Markdown → 飞书 docx，按目录树组织 |
| 索引/元数据 | 飞书多维表格（Bitable） | 字段：标题 / 分类 / 标签 / 摘要 / 更新时间 / 原文链接 / 向量库 doc_id / 同步状态 |
| 同步日志 | 多维表格另一张表 或 群机器人 | 每次同步的条数、耗时、失败项 |

用 Bitable 存索引的好处：飞书里能筛选、能做看板、能挂自动化流程，你自己找资料也方便。

### 7.2 实现方式

1. **飞书开放平台 → 创建企业自建应用**，只申请最小权限：`bitable:app`、`wiki:wiki`、`drive:drive`、`docx:document`。
2. 拿到 `app_id` / `app_secret`，用 `tenant_access_token` 调用。
