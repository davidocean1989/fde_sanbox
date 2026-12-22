代价：入库多花一点 CPU、多一份向量存储（10MB 级别）。

### G.4 换到 API embedding 后的实测收益

| 项目 | 本地模型 | 走 API |
|------|---------|-------|
| rag-mcp 容器内存 | 264 MiB | **113.5 MiB** |
| 整机可用内存 | 2.7 GiB | **2.9 GiB** |

embedding 外移省下约 150MB 常驻内存，检索质量还升了一档（bge-small → bge-m3）。
这两样同时到手，正是当初选择「本机不跑模型」的全部理由。

### G.5 当前服务器状态

- collection `kb`（1024 维）与 `kb_local`（512 维）各 3 个点，均为测试语料 → 待灌真实语料
- 公网仍走 quick tunnel，`https://adaptation-metres-result-knight.trycloudflare.com/mcp`；
  正式隧道仍待 `cloudflared tunnel login`（域名定为 `rag.hululugarden.com`）
- 环境变量在 `/srv/rag/.env`（明文存 key，文件权限建议收紧为 600）

---

