---
title: Cloudflare API Token 失效排查与更换流程
tags: [Cloudflare, 运维, 排错]
updated_at: 2026-10-05
---

## 一句话检索句
Cloudflare API Token 失效了怎么办？如何识别和更换？

## 结论
wrangler 部署时报 `Authentication error [code: 10000]` 或 `Invalid access token [code: 9109]` 即表示 Token 已失效。需到 Cloudflare 后台生成新 Token，并同步更新所有使用该 Token 的地方（环境变量、脚本、密钥管理）。

## 依据与数据
**失效特征报错：**
- `Authentication error [code: 10000]`
- `Invalid access token [code: 9109]`

**更换步骤：**
1. 登录 Cloudflare Dashboard → My Profile → API Tokens
2. 点击 "Create Token" 或 Roll 已有 Token
3. 权限选择：Account > Cloudflare Pages > Edit（如需 DNS 管理再加 Zone > DNS > Edit）
4. 生成后复制新 Token（只显示一次）
5. 更新部署环境变量 `CLOUDFLARE_API_TOKEN`
6. 验证：执行一次部署确认成功

**Token 权限清单（足球队财务项目）：**
- Cloudflare Pages: Edit
- Zone DNS: Edit（如需管理 DNS 记录）

**需要同步更新的位置：**
- 部署脚本/命令中的环境变量
- 个人密钥管理（SECRET.md 或密码管理器）
- 其他依赖该 Token 的自动化任务

## 适用边界
- Token 过期周期不确定，可能几个月到一年，不是固定时长
- 不同项目建议使用不同 Token，避免一个失效影响全部
- 未验证：Token 是否可以设置 IP 白名单、是否有调用频率限制
- 未验证：Roll Token 和 Create Token 的区别和对旧 Token 的影响
