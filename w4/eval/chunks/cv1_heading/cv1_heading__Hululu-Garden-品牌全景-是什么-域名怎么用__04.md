## 四、子域分工（个人基建，与品牌无关）

| 子域 | 干什么 | 详细文档 |
|---|---|---|
| `www` | 品牌官网 | 本文 |
| `rag` | 个人知识库 MCP 端点 + 自助首页（`/start.md`、`/drop`、`/review`） | `rag/知识库自助入口与限流口径`、`rag/知识库接入与提示词手册` |
| `api` | Anthropic API 反代（Claude 转发链路，Caddy 纯反代） | `hulu/Claude-自建转发链路` |
| `finance` | ZFC 足球队财务报表（Excel → HTML → Cloudflare Pages） | `zfc/ZFC足球队财务报表系统` |
| （代理订阅） | 个人翻墙用，凭据与订阅地址在 `secrets`，**不在本文** | `secrets/vps-*` |

