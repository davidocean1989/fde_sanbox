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

