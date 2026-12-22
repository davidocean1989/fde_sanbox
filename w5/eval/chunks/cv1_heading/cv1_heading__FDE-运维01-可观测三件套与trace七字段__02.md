## 三件套
| 层 | 记录什么 | 工具 | 回答什么问题 |
|---|---|---|---|
| 日志 | 结构化事件：请求、检索、模型调用、错误 | structlog + Loki / 云日志 | 「这一次为什么答错了」 |
| 指标 | 数值时间序列：延迟、QPS、token、错误率 | Prometheus + Grafana | 「整体健康吗，趋势在变差吗」 |
| Trace | 一次请求的完整调用链，含每步耗时和输入输出 | OpenTelemetry（GenAI 语义约定）+ Jaeger / Langfuse | 「慢在哪一步，错在哪一环」 |

