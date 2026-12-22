
**正式地址：`https://rag.hululugarden.com/mcp`**（长期不变，ChatGPT / WorkBuddy 连接器统一用这个）

### H.1 关键坑：Cloudflare API token 权限不足时报错具有迷惑性

用账号级 token 调 `POST /accounts/{id}/cfd_tunnel` 建隧道，缺权限时返回的是
`{"code":10000,"message":"Authentication error"}`——**看起来像 token 失效，实际是权限不够**。
同一个 token 读 zone、读写 DNS 全都正常，很容易误判成「token 坏了」。

建隧道必需的权限是：**Account → Cloudflare Tunnel → Edit**（外加 Zone → DNS → Edit 用于绑 CNAME）。
只在「Edit zone DNS」模板下生成的 token **建不了隧道**。

另：`cloudflared` 命令行**只认浏览器授权生成的 `cert.pem`**，不接受 API token
（`tunnel create` 的 `--origincert` 只能指向证书文件）。所以纯 API 路线必须自己拼凭据文件。

### H.2 全程走 API 建隧道的做法（无需浏览器授权）

```bash
# 1) 拿 account_id / zone_id
curl -s "https://api.cloudflare.com/client/v4/zones?name=hululugarden.com" \
  -H "Authorization: Bearer $TOKEN" | jq '.result[] | {zone:.id, account:.account.id}'

# 2) 建隧道（tunnel_secret 必须是 32 字节随机数的 base64）
SECRET=$(openssl rand -base64 32)
curl -s -X POST "https://api.cloudflare.com/client/v4/accounts/$ACCOUNT/cfd_tunnel" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d "{\"name\":\"rag\",\"tunnel_secret\":\"$SECRET\",\"config_src\":\"cloudflare\"}"

# 3) 手写凭据文件 /etc/cloudflared/<tunnel_id>.json
{"AccountTag":"<account_id>","TunnelID":"<id>","TunnelName":"rag","TunnelSecret":"<SECRET>"}

# 4) 绑 CNAME（必须 proxied: true）
curl -s -X POST "https://api.cloudflare.com/client/v4/zones/$ZONE/dns_records" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"type":"CNAME","name":"rag.hululugarden.com","content":"<id>.cfargotunnel.com","ttl":1,"proxied":true}'
```

### H.3 systemd 托管

`/etc/cloudflared/config.yml`：`url: http://127.0.0.1:8000` + `tunnel: <id>` +
