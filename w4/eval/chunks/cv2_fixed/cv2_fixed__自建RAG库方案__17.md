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
