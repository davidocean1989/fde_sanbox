---
title: FDE-运维01-可观测三件套与trace七字段
tags: [fde, 运维, trace, 可观测, 原子知识点]
updated_at: 2026-11-04
source: workbuddy
---

## 一句话
前九周证明「它能用」，这两周要证明「它不会出事」。客户的决策逻辑从来不是「效果好我就用」，而是「出问题的时候我能不能兜住」。

## 三件套
| 层 | 记录什么 | 工具 | 回答什么问题 |
|---|---|---|---|
| 日志 | 结构化事件：请求、检索、模型调用、错误 | structlog + Loki / 云日志 | 「这一次为什么答错了」 |
| 指标 | 数值时间序列：延迟、QPS、token、错误率 | Prometheus + Grafana | 「整体健康吗，趋势在变差吗」 |
| Trace | 一次请求的完整调用链，含每步耗时和输入输出 | OpenTelemetry（GenAI 语义约定）+ Jaeger / Langfuse | 「慢在哪一步，错在哪一环」 |

## 七个必记字段
`trace_id`、`step`（retrieve / rerank / generate / tool）、`model`、`prompt_version`、`prompt_tokens`、`completion_tokens`、`latency_ms`。

**缺 `prompt_version`，你就无法回答「上周改了 prompt 之后效果变差了吗」** —— 这是最常见的运维盲区。

## 一个高频错误
只做日志不做 trace。日志是线性的，trace 才是链路的 —— 排查慢请求时差距巨大。

## 出场标准
任何一个异常，5 分钟内能定位到环节。

## 出处
《FDE-12周转型教程》6.1；《FDE-12周逐日执行手册-融合版》W7 D5、W10
