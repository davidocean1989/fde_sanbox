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

