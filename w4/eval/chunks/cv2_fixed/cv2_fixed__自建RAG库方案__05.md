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
- [ ] SSH 只监听 Tailscale 网卡（或配合 `ufw` 只放行 Tailscale 网段）
- [ ] `fail2ban` 启用
- [ ] `ufw default deny incoming`；出站按需放行（80/443/对象存储/飞书 API）
- [ ] 所有容器以非 root 用户运行；Docker socket 不暴露
- [ ] `unattended-upgrades` 自动安全更新
- [ ] MCP 服务只监听 `127.0.0.1`，由 cloudflared 转发
- [ ] 日志不记录 token / 请求正文（只记路径、状态码、耗时）
- [ ] 密钥用 `age`/`sops` 加密后入库，明文 `.env` 不进 Git

### 5.5 一个必须知道的现实问题：大陆访问 Cloudflare

Cloudflare 在大陆没有节点，其 IP 段时常被干扰。你从北京访问 `mcp.yourdomain.com` 大概率是**能通但慢（150–300ms）、偶发抖动**。对 MCP 这种几 KB 的请求完全可接受，但要有备用方案：

- 备用入口：额外准备一个 **DNS only（灰色云）** 的子域名直连服务器 IP（香港 IP 直连质量通常优于绕 CF），加 Let's Encrypt 证书 + 应用层 token。平时不用，CF 不通时把 ChatGPT 连接器 URL 换过去即可，一分钟的事。
- 建议上线第一周做实测，再决定是否启用备用入口。

---

