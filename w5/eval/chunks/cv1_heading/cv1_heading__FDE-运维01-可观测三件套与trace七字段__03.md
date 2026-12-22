## 七个必记字段
`trace_id`、`step`（retrieve / rerank / generate / tool）、`model`、`prompt_version`、`prompt_tokens`、`completion_tokens`、`latency_ms`。

**缺 `prompt_version`，你就无法回答「上周改了 prompt 之后效果变差了吗」** —— 这是最常见的运维盲区。

