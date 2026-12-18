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
