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

