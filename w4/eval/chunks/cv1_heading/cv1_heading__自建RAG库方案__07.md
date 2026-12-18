## 5. 网络安全（重点）

### 5.1 核心手段：Cloudflare Tunnel，服务器 0 开放端口

```bash
# 服务器上只需要装 cloudflared，它主动出网连 Cloudflare，不需要任何入站端口
cloudflared tunnel create rag
cloudflared tunnel route dns rag mcp.yourdomain.com
# config.yml: ingress 把 mcp.yourdomain.com/mcp* → http://127.0.0.1:8000
```

效果：
- 服务器上 **ufw 可以做到入站全 deny**（只留 Tailscale 的 UDP 端口），公网扫不到任何端口。
- 源站 IP 永不出现在 DNS 里，DDoS 打不到源站。
- 免费，且不限带宽。

### 5.2 读写分离：这是最关键的一条

| 面 | 暴露方式 | 鉴权 |
|---|---|---|
| **只读检索面** `/mcp` | 公网（经 CF） | 匿名（OpenAI 明确允许只读 MCP 匿名运行）+ CF WAF + 速率限制 |
| **写入/管理面** | **仅 Tailscale** | Tailscale 身份 + 应用自身账号密码 |

也就是说：**ChatGPT 只能"读"，永远没有"删库"的能力。** 入库、重建索引、删文档这些危险操作，只在你自己的加密内网里做。

> 注意 OpenAI 官方原话："IP allowlist 不替代认证与授权"。所以不要把"只有我知道 URL"当成安全措施——要配合下面这几层。

### 5.3 Cloudflare 侧加固清单

- [ ] WAF 托管规则集开启 + Bot Fight Mode
- [ ] Rate Limiting：`/mcp*` 路径，单 IP 60 req/min，超限 challenge
- [ ] 自定义 WAF 规则：拦截非 `POST/GET` 的 `/mcp` 请求、拦截异常 UA
- [ ] `mcp.yourdomain.com` 使用**不那么好猜的子域名**（如 `rag-7f3c.yourdomain.com`），降低被扫描概率（属于 obscurity，不是 security，但很有效）
- [ ] SSL/TLS 模式设为 **Full (Strict)**，源站用 Cloudflare Origin CA 证书
- [ ] 开启 `Always Use HTTPS` + HSTS
- [ ] Cloudflare Zero Trust → Access：如果你的 MCP 走 OAuth，可用 CF Access 做身份层（但自建 OAuth 会提高被 ChatGPT 连接时的复杂度，可后置）

### 5.4 服务器侧加固清单

- [ ] SSH：**仅密钥登录**，`PasswordAuthentication no`，`PermitRootLogin no`
