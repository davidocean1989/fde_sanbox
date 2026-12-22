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

