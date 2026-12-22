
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

