# 自建 RAG 技术选型决策记录：Dify 为什么出局

> 来源：WorkBuddy 对话（2026-09-18 RAG 选型）；入库时间 2026-09-20。

威哥，路线定了：**Dify 出局，改自写极简栈**。这不是妥协，2C4G 下反而是更优解。

## 为什么 Dify 必须砍掉

不是"卡一点"，是**结构上装不下**。新版 Dify 的 compose 是 **15 个容器**（7 核心 + 8 依赖），官方文档写的 2C4G 只是"能起来"——社区实测常驻 **2.5–3.5GB**，索引时还会冲高。再加 embedding 模型必 OOM，而 OOM Killer 优先杀的是 worker，表现就是**"索引到一半静默失败"**，这种故障最难查。

顺带排掉另一个诱惑：AnythingLLM 内存很轻，但它的 MCP 是「作为客户端去连别人的服务」，Docker 版根本不暴露 MCP Server 端点，**喂不进 ChatGPT**。

## 推荐栈：把最耗资源的环节外包

**自写 FastMCP（180MB）+ Qdrant 限 512MB + Cloudflare Tunnel，常驻约 1.0GB，余量 2.5GB。**

关键动作是 **embedding 走外部 API，本机不跑模型**——硅基流动 BAAI/bge-m3 目前标价免费，中文 SOTA。5000 个片段就算走 OpenAI 付费也就 ¥0.4。省下的 2GB 内存，正好留给"知识库慢慢变大"。

## 这里有个坑，我提前处理了

2C4G 下 embedding 依赖外部 API，那 **API 挂了检索就全废**（因为查询本身也要调 API）。而**不同模型的向量空间不兼容**——简单切到备用 provider，查出来的是一堆噪声，等于检索归零。

正确解法是**双库**：入库时用本地小模型（fastembed，512 维）另建一个 `kb_local`，主 API 挂掉时自动切过去，返回值带 `degraded: true`。代价是入库多花几分钟 CPU、多占 10MB 存储；换来的是"服务商跑路/封号"不再是单点故障。这条已经写进 `server.py` 了。

另外两条硬规矩：**`EMBED_DIM` 一旦定为 1024 就别改**（换维度 = 重建全库）；**绝不在这台机器上跑 Ollama**。

## 交付了什么

`docker/` 目录，可直接上机：

- `docker-compose.yml` —— 三服务，均带内存硬上限（Qdrant 512m 且禁 swap，让它 OOM 重启好过拖垮整机）
- `server.py` —— `search_knowledge` / `search_personal` / `fetch_document` / `health`，含自动降级
- `index_docs.py` —— md 目录或 jsonl → 分块 → 入库，**幂等**（point id 由 doc_id+chunk 决定，重跑是覆盖不是追加）
- `Dockerfile` / `requirements.txt` / `.env.example`

Python 语法和 YAML 都校验过了。上机第一步：`--init` 建库 → `--dry-run` 看会切成多少块 → 再落库。

## 两个反直觉的提醒

**别急着开 Qdrant 的 on_disk。** 1 万片段的 float32 向量才 20MB，起步阶段默认全内存跑最快。等 RSS 逼近 400MB 再按「标量量化 → vectors on_disk → hnsw on_disk」三级降级。真要开第三级，**磁盘必须是本地 SSD**——官方数据：网络盘 0.9 rps，本地 SSD 13 rps，差 14 倍。
