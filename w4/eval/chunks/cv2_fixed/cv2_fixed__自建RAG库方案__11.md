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
