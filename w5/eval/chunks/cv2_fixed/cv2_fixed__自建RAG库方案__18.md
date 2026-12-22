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
