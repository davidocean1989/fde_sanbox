
**必须开 2GB Swap**，但不是当内存用，是防 OOM Killer 直接杀进程。

代价只有一个：没有 Dify 的可视化界面。补偿是 Qdrant 自带 Dashboard（走 Tailscale 访问）+ `health` 工具。说实话知识库建成后，日常就是"扔文档进去 + 在 ChatGPT 里问"，UI 边际价值很低。

成本：腾讯云香港 2C4G 约 ¥60–110/月。**先查续费价，付款后立刻关自动续费。**

---

下一步你挑：① 飞书索引同步脚本（上次定好的，还没做）② `bootstrap.sh` + Cloudflare Tunnel 配置（拿到服务器就能一把起来）③ 先把 `search_knowledge` 接进 ChatGPT 开发者模式跑通端到端。

我建议 **②③ 优先**——先让链路跑通、看见真实结果，比继续堆功能重要。
