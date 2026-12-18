## 附录 B · 关键命令速查

```bash
# --- 服务器初始加固 ---
adduser ops && usermod -aG sudo,docker ops
# 只粘贴你的公钥到 /home/ops/.ssh/authorized_keys
sed -i 's/^#\?PasswordAuthentication.*/PasswordAuthentication no/' /etc/ssh/sshd_config
sed -i 's/^#\?PermitRootLogin.*/PermitRootLogin no/' /etc/ssh/sshd_config
systemctl restart sshd
ufw default deny incoming && ufw allow in on tailscale0 && ufw enable
apt install -y fail2ban unattended-upgrades

# --- Cloudflare Tunnel ---
curl -L https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 -o /usr/local/bin/cloudflared
chmod +x /usr/local/bin/cloudflared
cloudflared tunnel login
cloudflared tunnel create rag
cloudflared tunnel route dns rag rag-xxxx.yourdomain.com
cloudflared service install          # 注册为 systemd 服务，Restart=always

# --- Qdrant 快照（备份前先打快照，保证一致性） ---
curl -X POST http://127.0.0.1:6333/collections/rag_default/snapshots
curl -X POST http://127.0.0.1:6333/snapshots   # 全库

# --- Postgres ---
docker exec -t dify-db pg_dump -U postgres dify | gzip > /srv/backup/dify-$(date +%F).sql.gz

# --- 备份到 R2 ---
restic -r s3:https://<acct>.r2.cloudflarestorage.com/rag-backup backup /srv/rag /srv/backup
restic -r s3:https://<acct>.r2.cloudflarestorage.com/rag-backup forget \
  --keep-hourly 24 --keep-daily 7 --keep-weekly 4 --keep-monthly 6 --prune

# --- 恢复演练（在临时机器） ---
restic -r s3:... restore latest --target /srv/rag
docker compose up -d
```

---

# 附录 C · 决策定稿与增补（2026-09-18）
