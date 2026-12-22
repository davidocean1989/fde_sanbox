## 依据与数据
**部署命令模板：**

```bash
export CLOUDFLARE_API_TOKEN="<your-token>"
export CLOUDFLARE_ACCOUNT_ID="<your-account-id>"
cd <部署目录>
npx wrangler@latest pages deploy . --project-name=<project-name>
```

**关键参数：**
- `CLOUDFLARE_API_TOKEN`：在 Cloudflare 后台生成，需包含 Cloudflare Pages:Edit 权限
- `CLOUDFLARE_ACCOUNT_ID`：Cloudflare 账户 ID，可在账户概览页面找到
- `--project-name`：Pages 项目名称，不是自定义域名

**部署流程特征：**
- 首次创建项目+部署，后续执行同名项目为更新
- 每次部署都会生成一个新的预览 URL（如 `https://xxx.football-finance.pages.dev`）
- 绑定的自定义域名会自动指向最新成功的部署
- wrangler 版本变化频繁，用 `@latest` 确保最新

**报错与排查：**
- Token 失效报错：`Authentication error [code: 10000]` 或 `Invalid access token [code: 9109]`
- 解决：去 Cloudflare 后台重新生成 API Token，权限选 Account > Cloudflare Pages > Edit

