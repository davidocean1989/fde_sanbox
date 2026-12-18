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
3. 导入真实语料（`scripts/ingest_ai_conversations.py` 先 `--dry-run --stats`）
4. restic 备份到 R2 + B2；写入面走 Tailscale
5. 飞书索引同步脚本

---

## 附录 G · 切换到 bge-m3 实录（2026-09-19）

### G.1 踩坑：硅基流动国内账号的 key 在境外站不认

同一串 key 打到两个站点的结果完全不同：

| 站点 | 结果 |
|------|------|
| `api.siliconflow.cn` | HTTP 200 ✅ |
| `api.siliconflow.com` | HTTP 401 `{"code":30014,"message":"Token is invalid."}` ❌ |

也就是说** Endpoint 要跟着账号注册地走，而不是跟着服务器所在地走**。
即便机器在硅谷，也只能打 `.cn`。实测硅谷 → 国内站单次请求约 **0.96s**（含建连），
走连接池后会更快；经公网（含 Cloudflare 绕行）一次完整检索实测 **2.3s**。

### G.2 为什么必须在换模型前就把库重建了

`EMBED_DIM` 从 512 → 1024，Qdrant 的 collection **维度不可变**，只能删库重建。
现在库里只有测试语料，代价是零；**等灌了几千条真实语料再换，就得全量重算 + 重新付费调用了**。

重建步骤：

