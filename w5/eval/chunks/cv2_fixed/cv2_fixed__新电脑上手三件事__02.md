./deploy.sh --dry      # 从飞书同步 → 生成页面 → 校验，不部署
```

看到页面数字与飞书一致就说明这台机器完全可用。

## 日常三条命令

```bash
./deploy.sh            # 同步 + 生成 + 部署 + 刷新知识库快照
./deploy.sh --dry      # 只看结果不上线
./deploy.sh --no-sync  # 跳过飞书，直接用本地快照
```

记账本身在飞书里做（手机原生 App 最方便），本机只负责"拉数 → 出页 → 上线"。

## 凭据在哪

- Cloudflare 发布令牌、Account ID、Zone ID：secrets 库 zfc-07
- 飞书 base_token、两张表的 table_id：secrets 库 zfc-09
- 本地 `zfc-finance/.env.local`（权限 600）从上述两条重建即可

## 常见故障

| 现象 | 原因 | 处理 |
|---|---|---|
| 同步报 user 身份过期 | 超过 7 天没开机 | 重新 `auth login` 扫码一次 |
| 扫码后仍显示过期 | 令牌落盘被拦 | 见 secrets zfc-10 的 keychain rename 段 |
| 部署 401 / Authentication error | CF token 失效或缺 Pages 权限 | 换 secrets zfc-07 的另一条或重建 token |
| 页面数字和飞书对不上 | 忘了跑同步 | `./deploy.sh` 重跑，不要手改 data/finance.json |
