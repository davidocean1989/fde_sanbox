## 配置三栏划分
| 该进配置 | 该进代码 | 绝对不许出现 |
|---|---|---|
| 地址、密钥、模型名、超时、top_k 默认值、开关 | 业务规则、prompt 模板结构、融合算法 | 代码里的明文密钥、日志里的密钥、Git 历史里的 .env |

做法：`pydantic-settings` 的 `BaseSettings` + `env_file=".env"`；提交 `.env.example`，不提交 `.env`。

