`credentials-file: /etc/cloudflared/<id>.json` + `no-autoupdate: true`。

服务单元 `/etc/systemd/system/cloudflared.service` 用
`ExecStart=/usr/bin/cloudflared --no-autoupdate --config /etc/cloudflared/config.yml tunnel run`，
`Restart=always`。已 `systemctl enable --now`，开机自启生效。

### H.4 验收（从北京 Mac 走公网）

| 项目 | 结果 |
|------|------|
| 握手 | HTTP 200，1.03s，serverInfo `personal-rag 4.0.5` |
| 检索「服务器一年多少钱」 | 1.84s，degraded=false，命中 3 条 |
| top1 | 成本与预算（0.7258） |

### H.5 又一次踩到 pkill 自杀

`pkill -f "cloudflared tunnel login"` 会匹配到自己所在的 ssh 命令行，把会话杀掉（exit 255 / 137）。
**凡是模式串出现在自己命令行里的，一律用 `pkill -x <进程名>`。**

### H.6 待办

1. 把 ChatGPT / 豆包连接器里的 URL 全换成 `https://rag.hululugarden.com/mcp`
2. Cloudflare 侧加 WAF 速率限制（`/mcp` 路径限流），防匿名端点被扫
3. 灌真实语料；restic 备份到 R2 + B2

---

## 附录 I：给公网检索面加访问鉴权（2026-09-19 实录）

### 起因：发现检索面其实没有锁

一直以来的假设是"域名不公开所以没人找得到"。实测推翻了这个假设：

```
curl -X POST https://rag.hululugarden.com/mcp \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'
→ 200 OK，直接返回完整工具清单

→ 再检索"成本 预算"，拿到服务器地域、配置、价格原文
```
