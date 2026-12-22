## 为什么 Dify 必须砍掉

不是"卡一点"，是**结构上装不下**。新版 Dify 的 compose 是 **15 个容器**（7 核心 + 8 依赖），官方文档写的 2C4G 只是"能起来"——社区实测常驻 **2.5–3.5GB**，索引时还会冲高。再加 embedding 模型必 OOM，而 OOM Killer 优先杀的是 worker，表现就是**"索引到一半静默失败"**，这种故障最难查。

顺带排掉另一个诱惑：AnythingLLM 内存很轻，但它的 MCP 是「作为客户端去连别人的服务」，Docker 版根本不暴露 MCP Server 端点，**喂不进 ChatGPT**。

