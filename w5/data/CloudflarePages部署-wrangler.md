---
title: Cloudflare Pages 静态网站部署（wrangler CLI 方式）
tags: [Cloudflare, 部署, 前端, 运维]
updated_at: 2026-10-05
---

## 一句话检索句
如何用 wrangler CLI 将静态 HTML 部署到 Cloudflare Pages？

## 结论
使用 `npx wrangler@latest pages deploy <目录> --project-name=<项目名>` 命令部署，需要提前设置 `CLOUDFLARE_API_TOKEN` 和 `CLOUDFLARE_ACCOUNT_ID` 两个环境变量。每次部署生成新的预览 URL，自定义域名自动指向最新部署。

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

## 适用边界
- 仅适用于静态站点（纯 HTML/CSS/JS），不支持服务端渲染
- 项目名和自定义域名的对应关系需要提前在 Cloudflare Pages 后台配置好
- 大型项目建议用 wrangler 配置文件而非纯命令行参数
- 未验证：wrangler 部署速率限制、是否有文件数量上限
