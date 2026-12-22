---
title: ZFC 财务 · 新电脑上手三件事
updated_at: 2026-10-30
tags: [zfc, 财务, 接手, 部署, 新设备]
---

# ZFC 财务 · 新电脑上手三件事

一句话检索句：换一台电脑维护 ZFC 足球队财务要做到哪几步 —— 授权飞书、装令牌保活、跑一次部署验证。

前提：这台电脑是 David 的 Mac，已装 WorkBuddy，且能连上个人知识库（MCP 端点 rag.hululugarden.com）。工程目录 `zfc-finance/` 随 WorkBuddy 工作区同步，无需重新下载。

## 第一步：看清当前账

先问知识库，不用先跑任何命令。public 库里有《ZFC 足球队财务现状快照》，含总收入、总支出、余额、分类构成和最近流水，带明确的数据截止日期。

要精确核对再到飞书原表（坐标在 secrets 库 zfc-09）。快照是时点值。

## 第二步：授权飞书（每台机器一次，之后不用再扫）

```bash
LARK=~/.workbuddy/binaries/node/cli-connector-packages/bin/lark-cli
$LARK auth login --domain base        # 出二维码，手机扫，页面上点"授权"
$LARK auth status --json              # user 显示 ready / valid 即可
```

每台机器各自授权，不要复制令牌文件（refresh token 刷新后旧的失效，会互相踢掉）。

## 第三步：装令牌保活

```bash
cd zfc-finance
./install-keepalive.sh
```

装完 launchd 每 6 小时自动续期一次，7 天的 refresh token 会一直顺延，**不用再每周扫码**。机制见 secrets 库 zfc-10。

## 第四步：验证链路

```bash
