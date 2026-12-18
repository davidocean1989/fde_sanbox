## 结论
wrangler 部署时报 `Authentication error [code: 10000]` 或 `Invalid access token [code: 9109]` 即表示 Token 已失效。需到 Cloudflare 后台生成新 Token，并同步更新所有使用该 Token 的地方（环境变量、脚本、密钥管理）。

