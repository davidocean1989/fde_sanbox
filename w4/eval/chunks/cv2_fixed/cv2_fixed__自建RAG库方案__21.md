
既然文档解析是差距，就补掉：

- `index_docs.py` 新增 **PDF / DOCX 支持**（`pypdf` + `python-docx`，纯 Python，镜像增加不到 5MB，内存几乎不增）
- **修了一个自己埋的 bug**：原先设了 50 字符的最低阈值，导致**一句话的短 Markdown 笔记会被静默丢弃**。现在按类型分开——md/txt 放宽到 10 字符（短知识点也能进库），PDF 保持 100 字符（抽不出文本基本就是扫描件）

验证结果：短 md、正常 PDF、DOCX 均能入库，扫描件被正确拦下并给出提示。

> 已知限制：PDF 只读**文本层**，不带 OCR。真正的扫描件需要 OCR 才能入库，2C4G 上跑 OCR 不划算——若真有大量扫描件，那才是该考虑 RAGFlow 的场景（你已确认不是这种情况）。

---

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
