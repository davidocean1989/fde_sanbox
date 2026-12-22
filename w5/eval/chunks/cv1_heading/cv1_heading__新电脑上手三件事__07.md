## 常见故障

| 现象 | 原因 | 处理 |
|---|---|---|
| 同步报 user 身份过期 | 超过 7 天没开机 | 重新 `auth login` 扫码一次 |
| 扫码后仍显示过期 | 令牌落盘被拦 | 见 secrets zfc-10 的 keychain rename 段 |
| 部署 401 / Authentication error | CF token 失效或缺 Pages 权限 | 换 secrets zfc-07 的另一条或重建 token |
| 页面数字和飞书对不上 | 忘了跑同步 | `./deploy.sh` 重跑，不要手改 data/finance.json |
