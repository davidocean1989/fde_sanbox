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

