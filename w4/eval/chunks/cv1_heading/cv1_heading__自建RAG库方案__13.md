## 9. 分阶段落地清单

**第 1 周 · 打通最小闭环**
1. 买服务器（4C8G，香港）→ 装 Docker → SSH 加固 → 装 Tailscale
2. Cloudflare Tunnel 建链，`mcp.yourdomain.com` 指向本机一个 hello-world
3. 部署 Qdrant + 一个最小 FastMCP（先返回固定文本）
4. 在 ChatGPT 开发者模式里注册连接器，验证能调通 ← **这一步通了，整个方案就成立**

**第 2 周 · 真正能用**
5. 部署 Dify，接入 bge-m3，导入 50–100 篇真实文档
6. MCP Server 改造成真实检索（连 Qdrant），调 top_k 与相关度阈值
7. 在 ChatGPT 里实际用一周，记录"检索不准"的案例，回头调分段策略

**第 3 周 · 安全与备份**
8. Cloudflare WAF / 速率限制 / 自定义规则
9. restic → R2 + B2，定时任务 + 校验
10. bootstrap.sh 写进私有 Git，做第一次恢复演练

**第 4 周 · 飞书同步**
11. 建飞书自建应用与知识空间、多维表格
12. 增量同步脚本 + cron + 告警
13.（可选）反向同步：飞书笔记 → 向量库

---

