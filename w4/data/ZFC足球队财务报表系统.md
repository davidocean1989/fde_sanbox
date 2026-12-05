---
title: ZFC足球队财务报表系统架构与运维手册
tags: [ZFC, 财务, 运维, 项目文档]
updated_at: 2026-10-05
---

## 一句话检索句
ZFC足球队财务报表系统的文件结构、数据分类和日常更新操作步骤是什么？

## 结论
ZFC足球队财务报表系统由 Excel 数据源 + 静态 HTML 展示页 + Cloudflare Pages 部署三部分组成。日常更新流程为：openpyxl 修改 Excel → Python 读取 Excel 生成 HTML → wrangler 部署到 football-finance 项目 → finance.hululugarden.com 生效。

## 依据与数据
**文件路径（项目目录）：**
- Excel：`/Coze/Drive/球队财务小助手/足球队财务报表.xlsx`
- HTML：`/Coze/Drive/球队财务小助手/足球队财务报表.html`
- 部署临时目录：`/tmp/zfc_deploy/`（HTML 复制为 index.html 后部署）

**Excel 结构（3 个 sheet）：**
1. 收入明细：日期、收入类别、来源/缴费人、金额、备注
2. 支出明细：日期、支出类别、用途/供应商、金额、备注
3. 收支汇总：类别、本月收入、本月支出、余额（共 9 行：赞助费/队费/活动收款/场地费/装备费/比赛报名费/其他/合计）

**收入分类：** 赞助费、队费、活动收款
**支出分类：** 场地费、装备费、比赛报名费

**部署目标：**
- Cloudflare Pages 项目名：`football-finance`
- 自定义域名：`finance.hululugarden.com`
- 部署命令：`npx wrangler@latest pages deploy . --project-name=football-finance`
- 需设置环境变量：`CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID`

**金额格式：** ¥#,##0.00
**日期格式：** YYYY-MM-DD
**收入明细排序：** 按日期倒序展示

## 适用边界
- 收支汇总表的行号固定（第 9 行为合计行），新增分类会导致行号偏移，需同步检查修改逻辑
- HTML 是全量重生成，不是增量修改，确保每次生成都读取 Excel 全部数据
- Cloudflare Token 有过期风险，部署失败先排查 Token 有效性
