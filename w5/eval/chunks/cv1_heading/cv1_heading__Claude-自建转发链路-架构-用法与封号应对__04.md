## 客户端用法

- Cherry Studio（Mac）：自定义服务商，Anthropic Base URL 填 https://api.hululugarden.com（OpenAI 栏留空），模型手动添加
- Claude Code（v2.1.314，~/.local/bin/claude）：cd 进项目目录 → claude-on → claude；自动设 ANTHROPIC_MODEL=claude-sonnet-5-5 / SMALL_FAST_MODEL=claude-haiku-5-5；claude-status 查链路。不要在家目录直启（会要求信任整个家目录）
- 手机：ChatBox，提供方选 Anthropic 协议，同一 Base URL + key，不需挂代理
- 省钱：一会话一事，完事 /clear；平时别挂 Opus

