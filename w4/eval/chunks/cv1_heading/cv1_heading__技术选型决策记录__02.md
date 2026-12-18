## 推荐栈：把最耗资源的环节外包

**自写 FastMCP（180MB）+ Qdrant 限 512MB + Cloudflare Tunnel，常驻约 1.0GB，余量 2.5GB。**

关键动作是 **embedding 走外部 API，本机不跑模型**——硅基流动 BAAI/bge-m3 目前标价免费，中文 SOTA。5000 个片段就算走 OpenAI 付费也就 ¥0.4。省下的 2GB 内存，正好留给"知识库慢慢变大"。

