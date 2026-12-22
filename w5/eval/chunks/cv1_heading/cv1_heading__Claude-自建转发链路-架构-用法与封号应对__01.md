## 架构

客户端（Cherry Studio / Claude Code / 手机 ChatBox）→ https://api.hululugarden.com → 43.153.119.230（txy-rag，Caddy v2.11.7 纯反代）→ api.anthropic.com。

- Cloudflare 灰云 A 记录，TTL 300（换机只改 DNS，5 分钟生效）
- Caddyfile：header_up Host api.anthropic.com + 去掉 X-Forwarded-For/Proto/Host 三标头
- 与 RAG 零冲突：RAG 走 cloudflared 出站隧道，不占本机 80/443
- 配置快照：dotcfg-snapshot/claude-relay/

