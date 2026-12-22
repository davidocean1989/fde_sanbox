## 附录 F · 部署实录（2026-09-19 · 腾讯云轻量硅谷 2C4G 实机验证）

机器：腾讯云轻量境外版 2C4G30M / 60G SSD / Ubuntu 24.04.4 LTS，IP [服务器IP-见部署文档]。
SSH 别名 `txy-rag`（`~/.ssh/config`），用户 `ubuntu`，密钥 `~/.ssh/id_ed25519_txy`。

### F.1 实测资源占用（全部服务起来后）

| 项目 | 实测 |
|------|------|
| rag-mcp（含本地 embedding 模型） | 264 MiB / 上限 384 MiB |
| rag-qdrant（空库） | 19 MiB / 上限 512 MiB |
| 整机可用内存 | 2.7 GiB |
| 系统自带 Swap | 1.9 GB（无需手工创建） |

### F.2 端到端验收记录

- `POST /mcp` initialize 握手 → 返回 `protocolVersion 2025-06-18`，serverInfo `personal-rag 4.0.5`
- `tools/list` → `search_knowledge` / `search_personal` / `fetch_document` / `health`
- `search_knowledge("备份有几个副本")` → 命中 1 条，score 0.5988，返回原文片段 + 来源
- 经 Cloudflare Tunnel 从公网复测同样通过（延迟可接受）

### F.3 实机踩到并已修复的 5 个坑

1. **腾讯云镜像的 `50-cloud-init.conf` 里 `PasswordAuthentication yes` 会压过后置 drop-in**。
   sshd 是「先声明优先」，所以加固文件必须改名 `00-hardening.conf`，且要删掉 cloud-init 那个文件。
   控制台宣称「绑定密钥后禁用密码登录」**不成立**，必须 `sshd -T` 实测验证。
2. **FastMCP 4.x 破坏性变更**：`FastMCP(stateless_http=..., json_response=...)` 已被移除，
   必须改成 `mcp.http_app(path="/mcp", stateless_http=True, json_response=True)` + `uvicorn.run()`。
3. **Cloudflare Tunnel 场景必须传 `host_origin_protection=False`**，
   否则请求里的 Host 头（公网域名）会被 DNS rebinding 防护拦掉。
4. **fastembed 返回 `numpy.float32`**，Qdrant 的 pydantic 模型序列化不了，
   必须 `[list(map(float, v)) for v in model.embed(texts)]`。
5. **`pkill -f "cloudflared tunnel"` 会杀掉自己的 shell**（模式匹配到自身命令行）。
   用 `pkill -x cloudflared` 代替。

### F.4 待办（按优先级）

1. 换正式隧道：`cloudflared tunnel login`（需浏览器授权）→ `cloudflared tunnel create rag`
   → 写 `/srv/rag/cloudflared/config.yml` → systemd 托管（quick tunnel 的域名重启即变，只能验试用）
2. 申请硅基流动 API key，把 `.env` 切回 `siliconflow / BAAI/bge-m3 / 1024`，**重建 collection**（维度变了）
