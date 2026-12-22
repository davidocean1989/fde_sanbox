## 结论
使用 `npx wrangler@latest pages deploy <目录> --project-name=<项目名>` 命令部署，需要提前设置 `CLOUDFLARE_API_TOKEN` 和 `CLOUDFLARE_ACCOUNT_ID` 两个环境变量。每次部署生成新的预览 URL，自定义域名自动指向最新部署。

