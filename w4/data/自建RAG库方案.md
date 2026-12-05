# 自建 RAG 知识库：完整方案

> 来源：工作区《自建RAG库方案.md》（含附录 C~I）；入库时间 2026-09-20。
> 脱敏说明：服务器 IP、令牌与密钥已剔除，需要时到 secrets 命名空间检索。

# 自建 RAG 库 · 完整方案（ChatGPT 优先 / Cloudflare 入口 / 飞书同步 / 多地备份）

> 制定日期：2026-09-18　适用对象：重度 ChatGPT 用户、域名托管在 Cloudflare、长期运维、允许"服务器会崩"的前提

---

## 0. 结论速览（先给答案，后面是理由）

| 问题 | 结论 |
|---|---|
| 买哪种云服务器 | **境外轻量服务器，香港优先、新加坡/东京次之**。推荐配置 **4 核 8G / 120GB SSD**。厂商首选腾讯云轻量（香港/新加坡）或阿里云轻量（香港），备选 Vultr 东京/新加坡 |
| RAG 框架 | **Dify（知识库管理） + Qdrant（向量库） + 自写 FastMCP Server（给 ChatGPT 用）** 三件套。想要文档解析质量极致再上 RAGFlow（需 16G 内存） |
| 怎么接进 ChatGPT | **远程 MCP Server（Streamable HTTP，路径 `/mcp`）**，注册为 ChatGPT 自定义连接器。只读工具可匿名运行（OpenAI 官方许可） |
| 网络安全 | **Cloudflare Tunnel** 出网建链 → 服务器 0 开放入站端口、源站 IP 永不暴露；叠加 WAF + 速率限制 + 读写分离 |
| 数据安全 | **3-2-1**：本机卷 + 厂商快照 + restic 加密增量到 Cloudflare R2 + 第二份到 Backblaze B2 + 本机 Mac 冷备 |
| 崩了怎么办 | 不靠"修"，靠**可重建**：全部 IaC（compose + bootstrap 脚本），新机器 15 分钟从 R2 恢复拉起 |
| 飞书同步 | 服务器 cron 增量推送：正文 → 飞书 Wiki，索引 → 飞书多维表格；失败告警走飞书群机器人 |

---

## 1. 最重要的一个设计原则：让 ChatGPT 当大脑，RAG 只当"检索器"

你"用得最多的是 ChatGPT"，这一条应该反过来决定整个架构：

- ❌ **不要**把 RAG 包装成"问答服务"（ChatGPT 问一句，服务器返回一个已经生成好的答案）。这样 GPT 只是转发器，你丢掉了它最强的推理、追问、交叉验证能力，而且答案风格被服务器里的模型锁死。
- ✅ **要**把 RAG 包装成"检索工具"。MCP 只暴露两个 tool：
  - `search_knowledge(query, top_k=8, namespace="default")` → 返回原文片段 + 标题 + 来源链接 + 更新时间 + 相关度分数
  - `fetch_document(doc_id)` → 返回该文档全文/指定章节

这样 ChatGPT 拿到原始材料后自己推理、自己引用、自己说"我没找到"。**这是自建 RAG 对 ChatGPT 用户最大的价值点，也是现成商业 RAG 产品做不到的。**

---

## 2. 架构总览

```
┌──────────────┐        ┌─────────────────────────────────┐        ┌────────────────────┐
│  ChatGPT     │ HTTPS  │  Cloudflare 边缘（你的域名）      │ Tunnel │  你的 VPS（香港）   │
│  (连接器)     │───────▶│  WAF / Bot Fight / Rate Limit    │◀──────▶│  cloudflared       │
└──────────────┘        │  Access(可选) / TLS 终止          │  出网   │  ── 0 入站端口 ──   │
                        └─────────────────────────────────┘        │  MCP Server(只读)  │
┌──────────────┐  仅 Tailscale/WireGuard（永不暴露公网）             │  管理面 / 写接口    │
│  你的 Mac     │──────────────────────────────────────────────────▶│  Dify / Qdrant     │
└──────────────┘                                                    └─────────┬──────────┘
                                                                               │ 出网（境外服务器，畅通）
                        ┌──────────────────────────────────────────────────────┼──────────────┐
                        ▼                        ▼                             ▼              ▼
                 ┌────────────┐          ┌──────────────┐            ┌──────────────┐  ┌──────────┐
                 │ 飞书 Wiki  │          │ 飞书多维表格 │            │ Cloudflare R2│  │Backblaze │
                 │ (正文副本) │          │ (索引/看板)  │            │ (备份主仓)   │  │B2(第二份)│
                 └────────────┘          └──────────────┘            └──────────────┘  └──────────┘
```

三条数据流方向要分清，这决定了地域选择：

1. **入站**（ChatGPT → MCP）：走 Cloudflare，请求极小（几 KB），150–300ms 完全够用。
2. **出站**（服务器 → 飞书 API / OpenAI / 对象存储）：服务器在境外，畅通无阻。**这是服务器必须放境外的核心理由。**
3. **管理面**（你 → 服务器）：走 Tailscale，**完全不上公网**。

---

## 3. 组件选型

### 3.1 核心三件套（推荐）

| 层 | 选型 | 理由 |
|---|---|---|
| 知识库管理 / 摄取 | **Dify**（开源，v1.6+） | 中文生态最好，Web UI 上传/分段/预览/重建索引，支持 PDF/DOCX/Markdown/表格，可换 embedding 模型；社区活跃 |
| 向量库 | **Qdrant** | 内存效率最高（标量/二值量化，10 万段落在 2G 内存内跑得动），payload 过滤可做命名空间/标签权限，快照（snapshot）机制天然适合备份 |
| ChatGPT 接入 | **FastMCP 自写 MCP Server**（Python，约 150 行） | 直连 Qdrant，返回"纯检索结果"，不被 Dify 的 Agent 流程干扰；延迟最低、可控性最强 |

> Dify 自带的 MCP 发布也能用（v1.6+ 原生支持，SSE 与 Streamable HTTP 两种端点），但那是把"整个应用"变成工具——返回的是 Dify 生成好的答案。想让 GPT 当大脑，就自己写检索型 MCP。两者可以并存：Dify 的 MCP 给别的客户端用，自写的给 ChatGPT 用。

### 3.2 Embedding 模型

- **中文首选 `BAAI/bge-m3`**（1024 维、8k 上下文、多语言、中英混排表现最好）。
  - 本地跑：CPU 可用（8G 内存的机器能跑，批量约 30–80 段/秒）；有 GPU 更好。
  - 走 API：硅基流动 SiliconFlow 的 `BAAI/bge-m3` 有免费额度；境外服务器也可直接用 OpenAI `text-embedding-3-large`。
- 省资源方案：`bge-small-zh-v1.5`（512 维）+ Qdrant 二值量化，内存占用降一个数量级。
- ⚠️ **一旦选定不要轻易更换**：换 embedding 模型 = 全库重新向量化。把模型名写进配置并备份。

### 3.3 什么时候上 RAGFlow

RAGFlow 的文档解析（版面分析、OCR、复杂表格、公式）明显强于 Dify 默认解析器。但它的 docker-compose 含 ES + MySQL + MinIO + Redis，**官方建议 4 核 / 16G / 50G+**。

- 你的资料以 PDF 扫描件、财报表格、论文为主 → 上 RAGFlow，配 4C16G。
- 以 Markdown / 网页 / 纯文本 / 普通 PDF 为主 → Dify 足够，4C8G 即可。

---

## 4. 云服务器推荐（重点）

### 4.1 先定地域：境外，香港优先

| 因素 | 境外（港/新/东京） | 境内（需要备案） |
|---|---|---|
| ICP 备案 | 不需要 | 域名解析到境内 IP 必须备案 |
| 出站到 OpenAI API | ✅ 直连 | ❌ 被墙，需代理（bge-m3 本地跑或国内 API 可绕开） |
| 出站到飞书开放平台 | ✅ 正常（略慢几十 ms） | ✅ 最快 |
| 出站备份到 R2 / B2 | ✅ 稳定 | ⚠️ 慢且不稳 |
| Cloudflare Tunnel 建链 | ✅ 连最近的香港/新加坡 PoP，极稳 | ⚠️ 从境内连 CF 边缘，抖动明显 |
| 大陆用户访问延迟 | 30–60ms（直连）；绕 CF 边缘 150–300ms | 10–30ms |

**结论：境外。** 理由不是"访问 ChatGPT"，而是**服务器出网自由 + 备份链路可靠 + 无需备案**。境内方案唯一的优势（飞书更快几十毫秒）不值得用备案和出网限制去换。

### 4.2 厂商与配置

| 档位 | 配置 | 月成本（参考） | 适合 |
|---|---|---|---|
| 轻 | 2C4G / 60GB SSD | ¥50–100 / $6–12 | Qdrant + 自写 MCP + API embedding，纯文本资料 |
| **中（推荐）** | **4C8G / 120GB SSD** | **¥120–220 / $24–48** | Dify 全家桶 + Qdrant + 本地 bge-m3 + 定时任务 |
| 重 | 4C16G / 200GB SSD | ¥280–450 / $60–90 | RAGFlow 深度解析 / 大量扫描件 OCR |

**厂商选择**

1. **腾讯云轻量应用服务器 Lighthouse · 中国香港 / 新加坡**
   - 优点：中文后台、支付宝/微信、客服响应快、自带基础 DDoS 防护、境外节点常年有活动价（入门档常低至百元/年级别，4C8G 档约 ¥120–200/月）
   - 注意：看清**续费价**（首购价 ≠ 续费价），下单前确认；轻量机带宽通常 3–5Mbps，够用（MCP 请求很小，备份走对象存储不走这台机的带宽计费）

2. **阿里云轻量 · 中国香港**
   - 优点：节点最全、生态完整、活动价常很低（2C4G 档曾到 ¥10/月级别）
   - 注意：轻量机高峰有 CPU 限频策略，长期跑 embedding 时留意

3. **Vultr · 东京 / 新加坡**（备选）
   - 优点：按小时计费、全球 30+ 机房随时重建、快照便宜、$6 起
   - 缺点：亚洲机房高峰期性能波动，无中文客服；**但"随时重建"这一点非常契合你"服务器会崩"的预期**

4. **不建议**：搬瓦工 / RackNerd / HostDare 这类低价年付机做生产 RAG——磁盘 IO 和售后是短板，你的数据是长期资产，不值得省这点钱。

5. **可以顺手薅**：Oracle Cloud 永久免费 ARM（4C24G）如果能抢到，用作**异地备份节点**或冷备机很好，但不要当唯一主力（有库存和回收风险）。

### 4.3 一个省钱但更稳的思路

**主力机 + 冷备机分离**：主力 4C8G 跑全套；再开一台 1C1G 的便宜机（甚至另一家厂商、另一个大洲）只做"每晚从 R2 拉取备份、校验完整性"的角色。成本增加不到 ¥30/月，但换来真正的异地容灾和"备份是否可恢复"的持续验证。

---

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

## 6. 数据安全与多地备份（重点）

### 6.1 3-2-1 落地为"4 份"

| # | 位置 | 形式 | 频率 | 作用 |
|---|---|---|---|---|
| ① | 服务器本机 | Docker volumes（Qdrant / Postgres / 原始文件） | 实时 | 热数据 |
| ② | 云厂商快照 | 整机快照 | 每周 1 次，保留 4 份 | 机器/系统级故障秒回滚（同地域，**不算异地**） |
| ③ | **Cloudflare R2** | restic 加密增量仓库 | 每 6 小时（数据）+ 每天（全量元数据） | **异地主备份**。$0.015/GB·月，**出网免费** |
| ④ | **Backblaze B2** | restic 第二个仓库（`rclone` 或 restic 原生 S3 后端） | 每天 | **第二厂商异地**，防 R2/Cloudflare 单点。约 $0.006/GB·月，且与 Cloudflare 有 Bandwidth Alliance，出网免费 |
| ⑤ | 你的 Mac | 每周一次 `rclone copy` 拉取导出包 | 每周 | 本地冷备，防"账号被封/欠费"这种最坏情况 |

### 6.2 备份什么（按恢复优先级）

1. **原始文档**（最高价值，不可再生）—— 必须备份
2. **Qdrant snapshot**（`POST /collections/{name}/snapshots`）—— 不备份也能从原始文档重建，但重新 embedding 要时间和钱
3. **Postgres / Dify 元数据** —— `pg_dump`
4. **配置文件**：`docker-compose.yml`、`.env`（加密）、`cloudflared` 的 `config.yml` 与 tunnel 凭据、Caddy/Nginx 配置
5. **Embedding 模型缓存** —— 可不备（能重新下载），但记下模型名与版本

### 6.3 备份工具与加密

```bash
# restic：自带 AES-256 加密 + 全局去重 + 增量，跨存储后端一致
export RESTIC_REPOSITORY=s3:https://<account>.r2.cloudflarestorage.com/rag-backup
export RESTIC_PASSWORD='<从 1Password 取>'

# 初始化
restic init

# 备份（先停写或先做 Qdrant snapshot，保证一致性）
restic backup /srv/rag --tag auto --exclude='*.log'

# 保留策略：7 天/4 周/6 月
restic forget --keep-hourly 24 --keep-daily 7 --keep-weekly 4 --keep-monthly 6 --prune

# 校验（异地机每天跑一次，这是"备份真的能恢复"的唯一证明）
restic check --read-data-subset=5%
```

**密钥管理**：restic 仓库密码 + R2/B2 的 access key + 飞书应用 secret，全部放 1Password；再打印一份纸质放家里。忘记 restic 密码 = 备份全废，这是唯一真正的单点。

### 6.4 比备份更重要的事：可重建性

你说"服务器会有崩的可能"——真正的安全感不来自备份，来自**"我知道 15 分钟能重建一台"**。

做法：
- 把所有部署写成代码（`docker-compose.yml` + `bootstrap.sh` + `Makefile`），放**私有 Git 仓库**（GitHub Private 或 CNB）
- `bootstrap.sh` 内容：装 docker → 装 cloudflared → 恢复 tunnel 凭据 → 从 R2 `restic restore` → `docker compose up -d` → 健康检查
- **每季度真做一次恢复演练**（新开一台按小时计费的机器跑一遍），演练完销毁。没演练过的备份等于没有备份。
- 用 Vim 记一份 `RUNBOOK.md`：崩了怎么办，一步一步写清楚。

### 6.5 崩了之后的检测与告警

- [ ] `docker compose` 所有服务 `restart: unless-stopped`
- [ ] `cloudflared` 用 systemd 托管，`Restart=always`
- [ ] **Uptime Kuma**（自建，可放在另一台便宜机上）探测 MCP 端点 + 飞书同步任务心跳
- [ ] 告警 → **飞书群机器人 Webhook**（你自己天天看飞书，这是触达率最高的通道）
- [ ] 备份失败也要告警——静默失败的备份最危险

---

## 7. 飞书定时同步

### 7.1 同步什么、怎么组织

飞书作为**可读副本 + 协作/检索入口**，不作为真相源（真相源永远是服务器 + R2）。

| 内容 | 落到飞书哪里 | 说明 |
|---|---|---|
| 文档正文 | 飞书知识库（Wiki）节点 | Markdown → 飞书 docx，按目录树组织 |
| 索引/元数据 | 飞书多维表格（Bitable） | 字段：标题 / 分类 / 标签 / 摘要 / 更新时间 / 原文链接 / 向量库 doc_id / 同步状态 |
| 同步日志 | 多维表格另一张表 或 群机器人 | 每次同步的条数、耗时、失败项 |

用 Bitable 存索引的好处：飞书里能筛选、能做看板、能挂自动化流程，你自己找资料也方便。

### 7.2 实现方式

1. **飞书开放平台 → 创建企业自建应用**，只申请最小权限：`bitable:app`、`wiki:wiki`、`drive:drive`、`docx:document`。
2. 拿到 `app_id` / `app_secret`，用 `tenant_access_token` 调用。
3. **增量同步**：以 `doc_id + content_sha256` 为键，本地维护一张 `sync_state` 表，只推送哈希变化的文档。全量推送会被频率限制打爆。
4. **限速与重试**：飞书写入 API 有 QPS 限制，脚本内做令牌桶（建议 ≤ 5 QPS）+ 指数退避重试 + 幂等 UPSERT（先按 doc_id 查，存在则更新、不存在则创建）。
5. **定时**：服务器 `cron` 每天 03:00（或在 Dify 之外单独一个容器跑 `python sync_feishu.py`）。
6. **告警**：同步失败/异常条数 > 阈值 → 飞书群机器人。
7. **脱敏**：同步前跑一遍规则过滤（API key、手机号、身份证、内部密码），这类内容不应该进飞书。

### 7.3 反向也值得做（可选）

飞书里你随手记的笔记，是很好的 RAG 语料。可以做一个反向同步：定期从指定飞书知识空间拉取新增/修改的文档 → 写回向量库。这样你在飞书里写的东西，ChatGPT 立刻能检索到。

---

## 8. 成本估算（月度）

| 项 | 低配 | 推荐配置 |
|---|---|---|
| VPS（4C8G 境外） | ¥60 | ¥120–220 |
| 对象存储 R2（50GB） | ¥6（≈$0.75） | ¥6 |
| 第二备份 B2（50GB） | ¥2.5（≈$0.35） | ¥2.5 |
| Embedding（本地跑） | ¥0 | ¥0 |
| Cloudflare（Free 计划） | ¥0 | ¥0 |
| 域名（已有） | ¥0 | ¥0 |
| 冷备小机（可选） | ¥25 | ¥25 |
| **合计** | **≈ ¥95/月** | **≈ ¥160–260/月** |

> Cloudflare Free 计划已包含 Tunnel、WAF 托管规则、速率限制，个人场景够用。

---

## 9. 分阶段落地清单

**第 1 周 · 打通最小闭环**
1. 买服务器（4C8G，香港）→ 装 Docker → SSH 加固 → 装 Tailscale
2. Cloudflare Tunnel 建链，`mcp.yourdomain.com` 指向本机一个 hello-world
3. 部署 Qdrant + 一个最小 FastMCP（先返回固定文本）
4. 在 ChatGPT 开发者模式里注册连接器，验证能调通 ← **这一步通了，整个方案就成立**

**第 2 周 · 真正能用**
5. 部署 Dify，接入 bge-m3，导入 50–100 篇真实文档
6. MCP Server 改造成真实检索（连 Qdrant），调 top_k 与相关度阈值
7. 在 ChatGPT 里实际用一周，记录"检索不准"的案例，回头调分段策略

**第 3 周 · 安全与备份**
8. Cloudflare WAF / 速率限制 / 自定义规则
9. restic → R2 + B2，定时任务 + 校验
10. bootstrap.sh 写进私有 Git，做第一次恢复演练

**第 4 周 · 飞书同步**
11. 建飞书自建应用与知识空间、多维表格
12. 增量同步脚本 + cron + 告警
13.（可选）反向同步：飞书笔记 → 向量库

---

## 10. 需要你拍板的几个点

1. **服务器**：腾讯云香港 4C8G / 阿里云香港 4C8G / Vultr 东京 —— 主要看你是否在意中文后台与支付宝，以及是否想要"按小时随时重建"的灵活性。
2. **RAG 框架**：Dify（省事、有 UI）还是 RAGFlow（解析质量高、要 16G 内存）。取决于你的资料是不是大量扫描件/复杂表格。
3. **飞书落地形态**：只要"索引进多维表格"，还是"正文也同步进 Wiki"。
4. **资料敏感度**：库里会不会有机密/个人信息？这决定要不要做命名空间隔离和脱敏。

---

## 附录 A · MCP Server 最小骨架（Python / FastMCP）

```python
# server.py —— 只读检索，给 ChatGPT 用
import os, httpx
from mcp.server.fastmcp import FastMCP

QDRANT = os.environ["QDRANT_URL"]          # http://127.0.0.1:6333
COLLECTION = os.environ.get("COLLECTION", "rag_default")
EMBED_URL = os.environ["EMBED_URL"]        # 本地 bge-m3 或 API
ALLOWED_NS = {"default", "public"}         # 白名单：不暴露私有命名空间

mcp = FastMCP("my-rag", stateless_http=True)

async def embed(text: str) -> list[float]:
    async with httpx.AsyncClient(timeout=30) as c:
        r = await c.post(EMBED_URL, json={"input": text})
        r.raise_for_status()
        return r.json()["data"][0]["embedding"]

@mcp.tool()
async def search_knowledge(query: str, top_k: int = 8, namespace: str = "default") -> list[dict]:
    """从个人知识库检索相关片段。返回原文片段、标题、来源链接、更新时间和相关度。
    不要编造，检索结果为空就明确告诉用户没找到。"""
    if namespace not in ALLOWED_NS:
        return [{"error": "namespace not allowed"}]
    vec = await embed(query)
    async with httpx.AsyncClient(timeout=30) as c:
        r = await c.post(f"{QDRANT}/collections/{COLLECTION}/points/search", json={
            "vector": vec,
            "limit": top_k,
            "with_payload": True,
            "filter": {"must": [{"key": "namespace", "match": {"value": namespace}}]},
        })
        r.raise_for_status()
    return [
        {
            "text": p["payload"]["text"],
            "title": p["payload"].get("title", ""),
            "url": p["payload"].get("url", ""),
            "updated_at": p["payload"].get("updated_at", ""),
            "score": round(p["score"], 4),
            "doc_id": p["payload"].get("doc_id", ""),
        }
        for p in r.json()["result"]
    ]

@mcp.tool()
async def fetch_document(doc_id: str, max_chars: int = 20000) -> dict:
    """按 doc_id 取回完整文档内容（截断到 max_chars）。"""
    async with httpx.AsyncClient(timeout=30) as c:
        r = await c.post(f"{QDRANT}/collections/{COLLECTION}/points/scroll", json={
            "filter": {"must": [{"key": "doc_id", "match": {"value": doc_id}}]},
            "limit": 500, "with_payload": True,
        })
        r.raise_for_status()
    pts = sorted(r.json()["result"]["points"], key=lambda p: p["payload"].get("chunk_index", 0))
    body = "\n\n".join(p["payload"]["text"] for p in pts)
    return {"doc_id": doc_id, "title": pts[0]["payload"].get("title", "") if pts else "",
            "content": body[:max_chars], "truncated": len(body) > max_chars}

if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="127.0.0.1", port=8000, path="/mcp")
```

要点：
- 只监听 `127.0.0.1`，公网访问完全交给 cloudflared。
- `ALLOWED_NS` 白名单兜底，防止通过参数越权访问私有命名空间。
- **没有任何写/删工具** —— 这是整个安全模型的基石。
- 注册到 ChatGPT：设置 → 连接器 → 开发者模式 → 新建 → URL 填 `https://mcp.yourdomain.com/mcp`。

## 附录 B · 关键命令速查

```bash
# --- 服务器初始加固 ---
adduser ops && usermod -aG sudo,docker ops
# 只粘贴你的公钥到 /home/ops/.ssh/authorized_keys
sed -i 's/^#\?PasswordAuthentication.*/PasswordAuthentication no/' /etc/ssh/sshd_config
sed -i 's/^#\?PermitRootLogin.*/PermitRootLogin no/' /etc/ssh/sshd_config
systemctl restart sshd
ufw default deny incoming && ufw allow in on tailscale0 && ufw enable
apt install -y fail2ban unattended-upgrades

# --- Cloudflare Tunnel ---
curl -L https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 -o /usr/local/bin/cloudflared
chmod +x /usr/local/bin/cloudflared
cloudflared tunnel login
cloudflared tunnel create rag
cloudflared tunnel route dns rag rag-xxxx.yourdomain.com
cloudflared service install          # 注册为 systemd 服务，Restart=always

# --- Qdrant 快照（备份前先打快照，保证一致性） ---
curl -X POST http://127.0.0.1:6333/collections/rag_default/snapshots
curl -X POST http://127.0.0.1:6333/snapshots   # 全库

# --- Postgres ---
docker exec -t dify-db pg_dump -U postgres dify | gzip > /srv/backup/dify-$(date +%F).sql.gz

# --- 备份到 R2 ---
restic -r s3:https://<acct>.r2.cloudflarestorage.com/rag-backup backup /srv/rag /srv/backup
restic -r s3:https://<acct>.r2.cloudflarestorage.com/rag-backup forget \
  --keep-hourly 24 --keep-daily 7 --keep-weekly 4 --keep-monthly 6 --prune

# --- 恢复演练（在临时机器） ---
restic -r s3:... restore latest --target /srv/rag
docker compose up -d
```

---

# 附录 C · 决策定稿与增补（2026-09-18）

## C.1 已定决策

| 项目 | 决策 |
|---|---|
| 称呼 | David / 威哥 |
| 服务器地域 | 中国香港 |
| 厂商 | **腾讯云轻量应用服务器（中国香港）** |
| RAG 框架 | **Dify** |
| 飞书同步 | **只同步索引到多维表格**，正文不进 Wiki |
| 敏感程度 | 含个人信息但非机密 → **命名空间隔离 + 自动脱敏** |

## C.2 厂商最终推荐：腾讯云轻量 · 中国香港

腾讯云和阿里云的香港轻量机价位接近，选腾讯云的三个具体理由：

1. **长期负载更友好** —— 阿里云轻量机是突发性能实例，持续跑 embedding 和定时入库会撞到 CPU 基线限频。你的场景是「长期跑 + 周期性批处理」，不是「低负载间歇访问」，这一条最伤。
2. **带宽与流量政策更清晰** —— 你的 MCP 请求极小，备份走对象存储不占这台机带宽，所以 3–5Mbps 完全够用。
3. 中文后台、微信/支付宝、客服响应快，境外节点常年有活动价。

**下单要点**
- 地域选「中国香港」，镜像选 **Ubuntu 22.04 或 24.04 LTS**
- 配置 **4 核 8G**，系统盘选 SSD，**不低于 120GB**
- 境外节点**不需要 ICP 备案**
- **先看清续费价再下单**——首购价和续费价经常差几倍
- 付款后立即**关闭自动续费**改用手动，避免忘记时被高价续订
- 额外开启**快照能力**（和整机备份不同，提供系统级回滚）

**买之前做一件事**：找腾讯云香港的测试 IP，在**晚高峰 20:00–22:00** 用 `ping` 和 `mtr` 各测一轮（电信/联通/移动最好都试）。厂商给的延迟是机房之间的，不是你家的。

## C.3 个人信息：命名空间隔离方案

你说「有个人信息，但不算特别机密」——这个定位下，**方案 B** 最合适：

| 方案 | 做法 | 评价 |
|---|---|---|
| A 严格隔离 | 私有命名空间只走 Tailscale，ChatGPT 永远拿不到 | 最安全，但你的主力工具用不了它 |
| **B 同端点分工具（推荐）** | `search_knowledge` 默认只搜 `public`；另有 `search_personal` 显式调用 | 平衡可用与安全 |
| C 全放开 | 混在一起 | 不建议 |

**为什么 B 是安全的**：ChatGPT 连接器绑定你自己的账号，URL 不公开，前面还有 CF WAF + 速率限制。真正能调到这个端点的只有你。

**配套的硬规则**

1. **始终通过工具而不是靠自觉** —— 入库时用 `--namespace personal --redact` 打标，自动化比记忆可靠。
2. **默认不搜** —— MCP 返回值带上 `namespace` 字段，让 ChatGPT 回答时能说明信息来源哪个区。
3. **脱敏规则自动跑** —— 手机号、身份证、银行卡、邮箱、API key 一律打码（脚本 `_PATTERNS`）。
4. **不要批量倒腾隐私内容** —— 偶发问答没问题，但别把整个私有库当成日常检索对象反复喂进去。

## C.4 AI 对话内容入库（新增，重要）

你提到「跟各个 AI 沟通后很多数据内容都会在」——这是最有价值的一类语料，也是最容易做砸的一类。三个必须先解决的问题：

### 坑一：导出文件不是线性结构

ChatGPT 的 `conversations.json` 里 `mapping` 是**树**，不是列表。每次「重新生成」或「编辑后重发」，旧答案不会被覆盖，而是长出一个兄弟分支。**直接遍历 JSON 会把你所有丢弃过的答案、重复提问、走岔的分支全部灌进知识库**，而且看起来"没什么问题"，等你发现检索质量差时已经晚了。

正确做法：从 `current_node` 沿 `parent` 回溯到根再反转。已封装在脚本里。

### 坑二：必须按「会话」切片，不能按「单条消息」

按单条消息切，等于把上下文撕碎。`### 我：这个方案怎么样？` 这样一条孤立提问，检索出来毫无价值。

脚本按**整个会话**聚合，保留完整问答链，并带上标题、模型、时间、轮数作为元数据。

### 坑三：全量导入等于灌噪声

对话记录里大部分是寒暄、随手试探、一次性查询。先粗筛（默认丢弃 < 400 字符的会话），更重要的是建立沉淀筛选习惯：

- **值得入库**：技术方案、决策过程、学习笔记、踩坑记录、你让 AI 写过的长文档
- **不值得**：打招呼、闲聊、一次性查询、纯信息查询

更精细的判定可以后续用一个便宜的模型批量打分，或靠你在 ChatGPT 里手动重命名标题来标记。

### 使用方法

```bash
# 1) 先在 ChatGPT 里导出：Settings → Data controls → Export data
# 2) 永远先看统计，别急着导入
python3 scripts/ingest_ai_conversations.py ~/Downloads/chatgpt-export --dry-run --stats

# 3) 调阈值后再落盘（md 可直接拖进 Dify 知识库）
python3 scripts/ingest_ai_conversations.py ~/Downloads/chatgpt-export \
    --min-chars 600 -o conversations.jsonl --md-dir ./conversations_md

# 4) 个人隐私内容
python3 scripts/ingest_ai_conversations.py ~/Downloads/chatgpt-export \
    --namespace personal --redact -o conversations_personal.jsonl

# Claude 导出包
python3 scripts/ingest_ai_conversations.py ~/Downloads/claude-export --source claude --dry-run --stats
```

脚本已用构造样本验证：正确剔除被抛弃的分支与隐藏系统消息，保留多模态图片占位，自动打「含代码」「含清单」标签，按内容哈希去重。

### 建议的入库节奏

不要一次导三年的历史。先导**最近 3 个月 + 你明确记得有价值的老对话**，跑顺了再逐步扩。语料质量远比数量重要——**1000 条干净语料的检索体验，远好过 10000 条带噪声的**。

## C.5 知识库成长路线

你说「随着内容越来越多，存的东西肯定会越来越多」——这里给一张对照表，让你知道什么时候该操心、什么时候不用管。

以 **bge-m3（1024 维）** 为基准：

| 片段数 | 原始向量 (float32) | 标量量化后 RAM | 二值量化后 RAM | 4C8G 够不够 |
|---|---|---|---|---|
| 1 万 | 40 MB | 10 MB | ~1.3 MB | 绰绰有余 |
| 10 万 | 400 MB | 100 MB | ~13 MB | 轻松 |
| 50 万 | 2 GB | 500 MB | ~65 MB | 稳 |
| 100 万 | 4 GB | 1 GB | ~130 MB | 需要调优 |
| 500 万 | 20 GB | 5 GB | ~650 MB | 需升配 |

> 换算参考：约 800 字一个片段，一段普通对话 ≈ 3–8 个片段。也就是说 **1000 篇高质量对话 ≈ 5000 个片段**，离需要操心的地方还很远。

**三个升级触发点**（盯 Qdrant 的常驻内存 RSS）

- **< 50 万片段**：4C8G 完全不用操心
- **50 万 – 100 万**：开启 Qdrant 标量/二值量化，把原始向量与 payload 索引放到磁盘（原始那份只在重排时才读），内存占用立刻降一个数量级
- **> 100 万**：升到 8C32G，或按时间做**冷热分库**——最近 2 年在热库实时检索，更早的归档到独立 collection，需要时才挂载

**磁盘从来不是瓶颈**：100 万片段的原文（中文 UTF-8 约 2.4KB/片）也就 2–3GB，加索引和元数据不到 10GB。真正的约束一直是**内存**。

## C.6 更新后的四周清单

原第 9 节的节奏不变，只做两处调整：

- **第 2 周第 5 步增补**：先跑 `--dry-run --stats` 看导出规模，**首批只导入最近 3 个月的对话 + 你手头最好的几十篇文档**
- **第 4 周飞书部分简化**：只做**索引入多维表格**（字段：标题 / 来源 / 命名空间 / 标签 / 更新时间 / 摘要 / doc_id），不做 Wiki 正文同步——省一半工作量，也避免飞书里堆一堆没人看的长文

---

# 附录 D · 2C4G 降级路线（2026-09-18 定稿）

预算收紧到 **2 核 4G**，这一条改变了选型：**Dify 出局，改成自写极简栈**。下面是理由、配置和已交付的代码。

## D.1 为什么 Dify 在 2C4G 上出局

不是"体验差一点"，是**结构上装不下**：

- 新版 Dify 的 `docker-compose.yaml` 是 **7 个核心服务 + 8 个依赖组件**（api、api_websocket、worker、worker_beat、web、plugin_daemon、agent_backend + weaviate、postgres、redis、nginx、ssrf_proxy、agent_ssrf_proxy、sandbox、local_sandbox）
- 官方文档最低要求写的就是 2C4G，但社区实测**容器全起来常驻 2.5–3.5 GB**，API 服务和 PostgreSQL 是大头，**索引文档时还会突然冲高**
- 你的库还要跑 embedding。bge-m3 光模型加载就要 2GB+，塞进 4GB 只剩 swapping

结论：**4GB 是 Dify 的底线，不是舒服线**。同一台机器上再加 embedding 模型，必 OOM，而且 OOM Killer 优先杀的往往是 worker——表现就是"索引到一半静默失败"，这种故障最难排查。

> 顺带排除另一个诱惑：AnythingLLM 内存很轻（~700MB），但它的 MCP 是**作为客户端去连别人的 MCP 服务**，Docker 版根本不对外暴露 MCP Server 端点。喂不进 ChatGPT，直接出局。

## D.2 推荐路线

| 组件 | 选型 | 常驻内存 | 说明 |
|---|---|---|---|
| 向量库 | Qdrant（单容器） | 512 MB（硬限） | 有 Web UI 便于排错，小内存可调，生态成熟 |
| 检索服务 | 自写 FastMCP（Python） | ~180 MB | 只读两个工具，代码约 200 行 |
| Embedding | **外部 API 为主** | 0 MB | 硅基流动 BAAI/bge-m3 目前标价免费 |
| 降级库 | 本地 fastembed 小模型 | 按需 200 MB | 仅在主 API 挂掉时懒加载，见 D.4 |
| 入口 | Cloudflare Tunnel | ~60 MB | 0 入站端口 |

**常驻合计约 1.0 GB，余量 2.5 GB。** 比 Dify 方案省了 2GB 以上，而且省下的这 2GB 正是给"知识库慢慢变大"用的。

## D.3 Embedding 走外部 API：这是本方案的核心取舍

2C4G 装不下本地 embedding 模型，那就**不装**。把最耗资源的环节外包出去：

| 方案 | 成本 | 中文质量 | 备注 |
|---|---|---|---|
| **硅基流动 BAAI/bge-m3** | **目前免费** | SOTA，1024 维 | 首选。境外机访问有 300–500ms 延迟，对批量入库无感 |
| OpenAI text-embedding-3-small | $0.02 / 百万 token | 良好 | 备用。境外机访问更快更稳 |
| 本地 fastembed bge-small-zh | 免费，占 200MB 内存 | 中等，512 维 | 只在降级库用 |

算笔账：5000 个片段 × 500 token ≈ 250 万 token，OpenAI 那条路也只要 **¥0.4**。跟省下的一台高配服务器相比，可以忽略。

### ⚠️ 三条必须记住的规矩

**一、维度一旦选定就不要改。** `EMBED_DIM` 写死 1024。换 providers 若维度不同，整个库必须重建——向量维度不一致，Qdrant 会直接拒绝写入。

**二、不同模型不能混查。** bge-m3 和 OpenAI 的向量空间完全不同。即使维度对齐（用 `dimensions` 参数），**主备切换也只是"应急能用"，不是无感热备**——切过去的那一刻，库里存的还是主模型的向量，检索质量会明显下降。真正的解法见下条。

**三、真正可用的降级是"双库"，不是"切换 provider"。** 入库时用本地小模型再建一个独立的 `kb_local`（512 维），主 API 挂掉时查它：

```bash
# 主库：API embedding，1024 维
docker compose run --rm mcp python index_docs.py --init
docker compose run --rm mcp python index_docs.py --input ./docs

# 降级库：本地小模型，512 维（离线跑，CPU 慢但一次性）
EMBED_PROVIDER=local EMBED_MODEL=BAAI/bge-small-zh-v1.5 \
COLLECTION=kb_local EMBED_DIM=512 \
docker compose run --rm mcp python index_docs.py --init
EMBED_PROVIDER=local EMBED_MODEL=BAAI/bge-small-zh-v1.5 \
COLLECTION=kb_local EMBED_DIM=512 \
docker compose run --rm mcp python index_docs.py --input ./docs
```

然后在 `.env` 里加 `FALLBACK_COLLECTION=kb_local`，服务端已内置：主检索抛异常时自动切降级库，返回值里带 `"degraded": true`，ChatGPT 会知道这批结果质量打折。

双写的代价：入库时多花几分钟 CPU，多占 10MB 存储。换来的好处是**"API 服务商跑路/封号/宕机"不再是单点故障**。

## D.4 必须做的三件事

```bash
# 1) 开 2GB Swap —— 不是当内存用，是防 OOM Killer 直接杀进程
fallocate -l 2G /swapfile && chmod 600 /swapfile
mkswap /swapfile && swapon /swapfile
echo '/swapfile none swap sw 0 0' >> /etc/fstab
sysctl -w vm.swappiness=10      # 平时尽量不用 swap，只在救命时兜底
echo 'vm.swappiness=10' >> /etc/sysctl.conf

# 2) 每个容器都设硬内存上限（已写进 docker-compose.yml）
#    Qdrant 512m 且禁用 swap —— 让它 OOM 重启，好过把整机拖垮

# 3) 绝对不要在这台机器上跑 Ollama / 任何本地大模型
#    7B 模型 CPU 推理单条 30–60 秒，且必然挤爆内存
```

## D.5 Qdrant 小内存配置：先别急着开 on_disk

有个反直觉的事实：**起步阶段你根本不需要省内存**。

以 512 维为例：1 万片段的 float32 向量只有 **20MB**，加 HNSW 图也不到 30MB。就算 10 万片段也就 200MB。所以**默认配置（全内存）直接跑**，快且省心。

只有当 RSS 逼近 400MB 时，才按顺序开这三道开关：

```python
# 开关一：标量量化 int8（内存降 4x，配合 rescoring 精度损失极小）
client.update_collection("kb", quantization_config=models.ScalarQuantization(
    scalar=models.ScalarQuantizationConfig(type=models.ScalarType.INT8, always_ram=True)))

# 开关二：原始向量放磁盘，内存只留量化后的（再降一个数量级）
client.update_collection("kb", vectors_config=models.VectorParamsDiff(on_disk=True))

# 开关三：HNSW 图也放磁盘（最后手段）
# Qdrant 官方实测：100 万向量可以只用 135MB RAM，但查询延迟从毫秒级升到秒级
client.update_collection("kb", hnsw_config=models.HnswConfigDiff(on_disk=True))
```

> 开关三有个硬前提：**磁盘必须是本地 SSD**。官方数据很清楚——网络存储 6366 IOPS 时 300MB 内存只有 0.9 rps，换本地 SSD（183k IOPS）同样内存能到 13 rps，差 14 倍。轻量云的 SSD 够用，但别把数据目录挂到网络盘上。

## D.6 你失去了什么，怎么补

放弃 Dify 换来自写栈，代价是**没有可视化管理界面**。补偿方式：

- **Qdrant 自带 Web UI**：`http://127.0.0.1:6333/dashboard`，能看到 collection、片段数、直接跑查询。**只在 Tailscale 内访问，不要走公网**
- **`health` 工具**：已在 MCP Server 里，ChatGPT 或监控脚本可直接问库里有多少片段
- **入库全靠 CLI**：`index_docs.py --dry-run` 先看会切成多少块，确认无误再落库

说实话，这个代价没想象中大——知识库建成后，日常操作就是"扔文档进去"和"在 ChatGPT 里问"，UI 的边际价值很低。

## D.7 成本与升级路径

- **2C4G 香港轻量**：约 ¥60–110/月（首购常有三折活动）。**下单前先查续费价，付款后立刻关自动续费**
- **Embedding**：硅基流动 bge-m3 目前免费；即便切 OpenAI，一年也就几块钱
- **升级触发点**：盯 `docker stats` 里 Qdrant 的 RSS。**超过 400MB** → 开标量量化；**超过 800MB 且已开量化** → 升到 4C8G

按上一版 C.5 的换算（1000 篇对话 ≈ 5000 片段），2C4G 撑到 **10 万片段**完全不费力。你离需要升级的地方，还有相当长的距离。

## D.8 已交付文件

```
docker/
├── docker-compose.yml   # 三个服务，均带内存硬上限，已校验 YAML 语法
├── Dockerfile           # python:3.12-slim
├── requirements.txt     # fastembed 默认注释掉（省 200MB，需要降级库时再开）
├── server.py            # MCP Server：search_knowledge / search_personal
│                        #             fetch_document / health，含降级逻辑
├── index_docs.py        # 入库：md 目录或 jsonl → 分块 → embedding → Qdrant（幂等）
└── .env.example         # embedding 配置
```

`server.py` 与 `index_docs.py` 均已通过 Python 语法校验。上机后第一步先跑：

```bash
docker compose up -d qdrant
docker compose run --rm mcp python index_docs.py --init
docker compose run --rm mcp python index_docs.py --dry-run --input ./docs   # 看规模
```

---

# 附录 E · 与 AnythingLLM 方案的对比（2026-09-18）

ChatGPT 给了一个基于 AnythingLLM 的方案。这里做一次不带立场的对比。

## E.1 先纠正我上一轮的一句话

上一轮我说「AnythingLLM 出局」，**这个说法不准确，收回**。

准确的事实是：

- AnythingLLM **本体不直接提供远程 MCP Server**。官方文档（mcp-compatibility/docker）写得很清楚：Docker 版支持的是「加载别人的 MCP Server 作为工具」，自身不对外暴露 MCP 端点
- 但是社区有**第三方桥接服务**（`anythingllm-mcp-server`，推荐用 `@telekosmos/anythingllm-mcp-server` 这个 fork，上游包有 bug），它把 AnythingLLM 的 REST API 包装成 MCP tools，**支持 stdio / HTTP-SSE / Streamable HTTP**，端点 `/mcp`

所以「AnythingLLM + 桥接」是一条**能跑通的真实方案**，不是伪方案。前提是接受多挂一个非官方组件。

## E.2 客观对比

| 维度 | A · 自写 FastMCP + Qdrant | B · AnythingLLM + 桥接 |
|---|---|---|
| 常驻内存 | **~1.0 GB** | ~1.5 GB（官方建议 4 GB） |
| 调用跳数 | 3 跳 | 4 跳（多一个桥接进程） |
| 官方维护 | 自己维护 200 行 | MCP 桥接方是第三方 fork |
| **返回什么** | **原文片段，ChatGPT 推理** | 默认 chat 模式返回已生成的答案 |
| 文档格式 | md / txt / PDF / DOCX（不含扫描件） | **PDF / DOCX / PPT / 网页 / 字幕** |
| 管理界面 | 无（CLI + Qdrant Dashboard） | **有完整网页 UI** |
| 网页内聊天 | 无 | **有，可直接跟知识库对话** |
| 检索可定制 | **完全可控**（混合检索、重排、命名空间） | 黑盒，配置项有限 |
| 上手成本 | 要懂命令行 | 半天搞定 |
| 社区规模 | 无 | 63k stars |

## E.3 它确实比我强的地方，我不装

三条，都是实打实的：

1. **开箱即用的 UI**——拖个 PDF 进去就完事，看 chunk、调参数都在网页上。我的方案全靠命令行，家人或同事要用起来几乎不可能。
2. **文档解析覆盖面**——支持 PPT、网页、Excel、音视频字幕。我之前只有 md/txt/jsonl，这个差距是真差距。
3. **自带聊天界面**——不是所有查询都要过 ChatGPT，直接在它网页里问更顺手，尤其批量整理资料的时候。

第 2 条我已经补上了（见 E.6），但 1 和 3 是结构性差异，补不了。

## E.4 真正的分歧点：谁来当大脑

这是表格之外唯一重要的事。

桥接服务暴露的工具主要是 `chat`（chat / query 两种模式）。**默认是 chat 模式**——AnythingLLM 收到问题后自己调 LLM 生成答案再返回。这条链路下：

- ChatGPT 退化成**转发器**，它最强的推理、追问、交叉验证全被架空
- 你**付两份 LLM 钱**（一次给 ChatGPT，一次给 AnythingLLM 背后的模型）
- 答案不满意时，你没法让 ChatGPT 去翻原文，因为它手里只有二手结论

这正好踩在第 1 节那条原则上：**ChatGPT 当大脑，RAG 只当检索器**。

要救，必须改成 **query 模式**（纯检索，返回 sources 不调 LLM）。能救，但意味着你要去读第三方 fork 的代码确认它没偷偷调 LLM——这已经比自己写 200 行更累了。

## E.5 我的判断，以及什么时候该改选它

**坚持 A**，理由是它更贴合你最在意的那个点：「我用的最多的是 ChatGPT，因此必须要符合它」。A 天生为这个目标而建；B 原本是"做一个独立聊天应用"，被桥接后勉强接进 ChatGPT，中间多一层非官方组件。

但有三种情况建议你改选 B：

1. **希望家人或同事也能往库里放东西** → UI 是刚需，命令行指望不了别人
2. **资料大量是 PPT / 扫描件 / 网页存档** → 它的解析器省下的时间很可观
3. **完全不想维护代码** → 这是最正当的理由，维护成本是真实的

如果选 B，建议姿势：AnythingLLM 里**只用 query 模式**，并在 ChatGPT 连接器里把工具描述写成"这是原文检索工具"，别让它收到二手答案还当事实引用。

## E.6 顺手补掉 A 的两个短板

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

```bash
docker run --rm --network rag_default -e QDRANT_URL=http://qdrant:6333 rag-mcp \
  python -c "from qdrant_client import QdrantClient; QdrantClient(url='http://qdrant:6333').delete_collection('kb')"
docker compose run --rm mcp python index_docs.py --init          # 重建 1024 维
docker compose run --rm mcp python index_docs.py --input ./docs   # 重新入库
```

### G.3 降级路径已真正落地（此前是空的）

方案 D.4 承诺的降级此前只有代码分支、没有数据支撑 —— `FALLBACK_COLLECTION` 为空时，
主 embedding 挂掉会直接抛异常。**现在是真双写**：

- `index_docs.py` 每批 payload 写两遍：主库用 bge-m3(1024)，降级库用本机 bge-small-zh(512)
- 两库的 point id 完全一致，所以 `doc_id / chunk_index` 可以对得上
- 加了维度自检：本地模型实际维度与 `LOCAL_EMBED_DIM` 不符时首次入库就直接报错，避免静默写入废库
- 实测：把 `embed_api` 替换成必抛异常的函数后，检索自动切到 `kb_local`，
  `degraded=true`，且返回的 top1 仍是正确文档（0.6534）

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

## 附录 H · 正式隧道上线（2026-09-19 14:02）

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

不需要任何凭据。而 `rag.hululugarden.com` 挂了 Cloudflare 签发的公开证书，会出现在证书透明度日志（crt.sh 可查），属于自动化扫描能发现的资产。也就是说：库是公网的，只是门牌号不明显。

这个认知直接决定了能不能往库里放明文密钥 —— 门没锁的时候放钥匙进去是不行的。

### 做法

在 `server.py` 加一层 `AuthMiddleware`，要求 `Authorization: Bearer <ACCESS_TOKEN>`（同时兼容 `X-Api-Key` 头）。

三个细节值得记：

1. **中间件顺序必须是 限流 → 鉴权**。反过来（先鉴权后限流）的话，无凭据请求根本走不到限流计数，等于给了无限次爆破 token 的机会。
2. **用 `hmac.compare_digest` 而不是 `==`**。字符串 `==` 比较会在第一个不同字符处提前返回，可被时序侧信道逐字符猜出 token。
3. **留空则放行**，方便本地调试，但启动时会打 warning。

### 部署

```bash
# .env 追加（权限 600，值不要出现在命令行里，走 stdin）
ACCESS_TOKEN=<openssl rand -hex 32>

docker compose build mcp && docker compose up -d mcp
```

### 验证（三条都过）

| 场景 | 期望 | 实测 |
|---|---|---|
| 无凭据 | 401 | 401 |
| 错误 token | 401 | 401 |
| 正确 token | 200 | 200，检索正常 |

### 对 ChatGPT 连接器有没有影响

没有。ChatGPT 自定义连接器支持 Custom header，`Authorization: Bearer <令牌>` 填进去即可。WorkBuddy 侧改 `~/.workbuddy/mcp.json` 加 `headers` 字段。**补 header 之前 ChatGPT 会报 401**，这是预期内的。

### 密钥入库

凭据全部进 `secrets` 命名空间，不进默认的 `public`，这样普通检索不会被密钥片段污染。

`search_knowledge` 的工具描述里补了一句"问 key/token 时走 namespace=secrets"，模型看到后自己去那儿找，不需要用户手动指定命名空间。

分片安全性：`CHUNK_CHARS=700`、`CHUNK_OVERLAP=80`，密钥的"值"字段只有 40~66 字符，即使段落边界恰好落在值之后，80 字符的 overlap 也足以把它带进下一个 chunk，不会被截断。实测入库 4 个片段，检索能拿到完整值。

### 轮换流程（记一下，省得下次现想）

ACCESS_TOKEN 轮换是两步，漏一步就连不上：

1. 改服务器 `/srv/rag/.env` 的 `ACCESS_TOKEN` → `docker compose build mcp && docker compose up -d mcp`
2. 同步更新**所有** AI 平台连接器里配的 header（ChatGPT、WorkBuddy 两台 Mac 各一份）

其它密钥：GitHub / 硅基流动 / Cloudflare 建议 90 天一轮。

### 补充：改成多令牌（同日）

只有单个 `ACCESS_TOKEN` 时，ChatGPT / WorkBuddy / 豆包 / MacBook 共用一把钥匙——轮换或某个平台出问题，所有入口要一起改。

改成 `ACCESS_TOKENS`（逗号分隔，旧变量仍兼容合并）。**每个接入方发一个**，好处是单独吊销：豆包那个不想要了，从列表里删掉重建容器即可，ChatGPT 和 WorkBuddy 无感。

比对逻辑注意一点：

```python
ok = any(hmac.compare_digest(supplied, t) for t in ACCESS_TOKENS)
```

不要图省事写 `supplied in ACCESS_TOKENS`——`in` 走等值比较，和 `==` 一样会在首个不同字符提前返回，时序侧信道的老问题又回来了。

### 豆包侧配置（要加 header，入口不太一样）

豆包电脑版：**左侧「技能·连接器·伙伴」→ 连接器 → 右上角「+ 新建」→ 新建自定义连接器**

- 传输类型：HTTP
- 服务器 URL：`https://rag.hululugarden.com/mcp`
- 自定义 Headers → 添加：
  - Header 名称：`Authorization`
  - Header 值：`Bearer <令牌>` ← **Bearer 后面必须留一个空格**，漏了会 401

已实测：豆包的自定义连接器支持自定义 header，加鉴权不会挡住接入。

两个已知限制：
1. **只在添加它的那台电脑上生效**，不会同步到其它电脑或手机。
2. 豆包此前的问题不在鉴权——它能握手、能列出工具，但会拒绝调用 `search_knowledge` 并谎报"查到 0 条"。加 header 只解决认证，不解决这个调用意愿问题。

### 再改：一接入点一令牌（2026-09-19 二次调整）

用户指出「通用令牌」没有道理——ChatGPT 当时还没配置，正好每个平台发一条。于是彻底拆开，**旧的通用令牌（86607b72…）已作废**：

| 接入点 | 状态 |
|---|---|
| ChatGPT 自定义连接器 | 新令牌，待首次配置时使用 |
| 豆包自定义连接器 | 新令牌 |
| WorkBuddy · Mac mini | 已写入 `~/.workbuddy/mcp.json` |
| WorkBuddy · MacBook | 待在那台机器上手动配 |

配置写在 `/srv/rag/.env` 的 `ACCESS_TOKENS`（逗号分隔），**上方注释标明每条对应哪个接入点**——否则一个月后面对四个 64 位十六进制串，根本分不清该删哪个。

### 踩到的坑：一个 chunk 里挤多条密钥，会召回错的令牌

拆完之后实测发现严重问题：问「ChatGPT 的令牌」，召回来的却是 WorkBuddy 的。原因很直白——700 字的 chunk 把两条令牌切进了同一片，**问 A 召回 B，拿到错的令牌比查不到更糟**。

试过改措辞（加互斥声明、把「四条」改成「多条」、用「笔记本/台式机」替代机型名），效果时好时坏，是在局部极小值里打转。

最后用了结构解法，两步：

1. **一条令牌一个文件**。`rag-token-chatgpt.md` / `rag-token-doubao.md` / `rag-token-wb-mini.md` / `rag-token-wb-macbook.md`，主文件只留规则说明和指针。这样每个 chunk 天然只含一条令牌，不可能召回错的。
2. **凭证类文档用小分片**。`CHUNK_CHARS` 改为可配（默认 700），入 secrets 时用 `CHUNK_CHARS=320`。

改完 6 条凭据全对（ChatGPT / 豆包 / Mac mini / MacBook / GitHub / 硅基流动）。

### 重建 secrets 索引的固定动作

分片参数变了，**旧的 point id 不会自动消失**（id 是 `uuid5(ns|doc_id|chunk_index)`，切片数一变就对不上）。必须先按 namespace 清空再入：

```bash
# 1. 清空（两个 collection：主库 + 降级库）
docker compose run --rm -T --entrypoint python mcp - <<'PY'
import httpx
for col in ("kb", "kb_local"):
    httpx.post(f"http://qdrant:6333/collections/{col}/points/delete?wait=true",
               json={"filter": {"must": [{"key": "namespace", "match": {"value": "secrets"}}]}}, timeout=30)
PY

# 2. 用小分片重新入库
docker compose run --rm -T -e CHUNK_CHARS=320 -v /srv/rag:/app --entrypoint python mcp \
  index_docs.py --input /app/corpus/secrets --namespace secrets
```

漏掉第 1 步，新旧片段会并存，检索时旧的那批照样被召回。

### 修订：令牌按"平台"发，不按"设备"发（2026-09-19 三次调整）

一开始给 WorkBuddy 发了两条令牌（Mac mini 一条、MacBook 一条），理由是「连接器配置是本机文件，两台各一份」。用户质疑：连接器不是跟着 WorkBuddy 这个软件的吗？一个平台一条就够了。

**这个质疑是对的，我把"设备"和"平台"混为一谈了。**

事实层面（实证过）：

```
~/.workbuddy/mcp.json        本机真实文件，不是软链接
setup-macbook.sh 的同步清单：
  DOT_DIRS="memory skills"
  DOT_FILES="MEMORY.md SOUL.md IDENTITY.md USER.md BOOTSTRAP.md settings.json"
  ↑ 没有 mcp.json
```

连接器配置确实不跟账号走、也不走 iCloud（刻意排除，因为内含本机 connector 端口，同步过去会指向不存在的服务）。两台 Mac 确实要各填一次。

但**"要填两次"不等于"要两条令牌"**。WorkBuddy 只是一个平台，两个配置文件填同一个值即可。设备级隔离的收益也站不住：真丢一台 Mac，那机器上还有 SSH 密钥、浏览器登录态这些更严重的东西，单独吊销一个只读检索令牌没多大意义，反而多一处维护。

最终：**三条令牌 —— ChatGPT / 豆包 / WorkBuddy**。MacBook 那台手动填 WorkBuddy 那条同样的值。

（已废弃的两条：通用令牌 86607b72、MacBook 令牌 77436de7，实测均返回 401。）

顺带修掉一个分片问题：单条令牌的 md 如果超过 CHUNK_CHARS，会被切成两片，值在第一片，而问「MacBook 要填什么」偏偏命中第二片——召回了片段却拿不到值。把这类文件压到 320 字以内，保证一片装下。

### ChatGPT 接入：路径内嵌令牌（2026-09-19 晚）

实测 ChatGPT 自定义连接器的身份验证下拉**只有 OAuth / 无身份验证 / 混合**，没有自定义 header 入口（此前查到的"支持 Custom header"说法不适用于当前版本）。

业界通行解法：**令牌嵌 URL 路径**。AuthMiddleware 扩展为三种凭据任选其一：

1. `Authorization: Bearer <令牌>`（WorkBuddy / 豆包继续用）
2. `X-Api-Key: <令牌>`
3. `/mcp/<令牌>` —— 校验通过后把路径重写回 `/mcp`、注入标准 Bearer 头再转给应用；路径带了东西但无效则直接 401，**不回落到 header**（避免"路径乱填 + header 正确"的含混状态）

ChatGPT 连接器填法：URL = `https://rag.hululugarden.com/mcp/<chatgpt令牌>`，身份验证选**无身份验证**。

验证结果：路径令牌 200 / 路径错令牌 401 / 裸 /mcp+header 200 / 无凭据 401 / 豆包 header 200，五场景全过，路径令牌端到端检索正常。

安全边界：完整 URL 等同于密钥（clawterminal 的文档说得很直白——"The URL is the credential"）。路径会进 Cloudflare 日志但那是自己的账号，可见范围与 header 无异；不进 CT 日志（CT 只记证书不含路径）。泄露时吊销那一条令牌即可。


### Kimi 接入结论（2026-09-20）：网页版接不了，只有开发者入口能接

调研结论（负结论也要记，省得下次再查一遍）：

**kimi.com 网页版对话没有 MCP 连接器入口。** 官方所有 MCP 文档都在 `kimi.com/code/docs/` 这条编程产品线下——Kimi Code CLI、Kimi Code for VS Code；另一处是开发者平台 `platform.kimi.com/playground`（官方只说明同步 ModelScope 托管的 MCP 服务，能否填自定义 URL 未证实）。消费者网页聊天只字未提 MCP。

能接的三个入口及可行性：

| 入口 | 远程 HTTP MCP | 自定义 header | 结论 |
|---|---|---|---|
| kimi.com 网页版 | — | — | **无入口，接不了** |
| Kimi Code CLI | ✅ `--transport http` | ✅ `--header "Authorization: Bearer …"` | 唯一明确可行的路，配置落 `~/.kimi/mcp.json` |
| Kimi Code for VS Code | ✅ http 类型 | 官方只提 OAuth，header 填法存疑 | 需实测 |
| Kimi Playground | 存疑 | 存疑 | 官方只讲同步 ModelScope 托管服务 |

CLI 配法（官方示例格式）：

```bash
kimi mcp add --transport http personal-rag https://rag.hululugarden.com/mcp \
  --header "Authorization: Bearer <kimi令牌>"
# 等价于 ~/.kimi/mcp.json：
# {"mcpServers":{"personal-rag":{"url":"https://rag.hululugarden.com/mcp",
#   "headers":{"Authorization":"Bearer <kimi令牌>"}}}}
```

注意一个易错点：HTTP 模式必须走 headers，**不能写进 env**（env 只对 stdio 子进程生效，写进去会 401）。

已按"一平台一令牌"给 Kimi 发了第四条令牌（19c71a44…），服务端四令牌全部验证 200。
