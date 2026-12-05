# W3 · 护栏登记

> 这份 README 回答三个问题：W3 的 trace 埋点在哪、当前记了几个字段、离理论七字段还差什么。
> 它是**索引，不是源码**。下列行号已于 2026-12-03 在本机逐条复核。

## 1. 本周护栏清单

| 护栏 | 解决什么问题 | 代码位置 | 口径（具体值） |
|---|---|---|---|
| 单请求链路记录 | 慢在哪一步、错在哪一环可回放 | `t16/agent_loop.py:23` 建 trace，`:45` / `:88` 追加 | **6 字段**：`step` / `tool_name` / `arguments` / `result` / `latency` / `tokens` |
| 第二入口 | t17 复用同一套埋点 | `t17/agent_loop.py:6` 文档字符串「trace 六要素」，`:30` 建 trace，`:46` / `:80` 追加 | **实际 5 字段**：`step` / `tool_name` / `arguments` / `latency_ms` / `tokens`（**无 `result`**） |
| 循环急停 | 防模型在「调工具→回填」里无限打转 | `t17/agent_loop.py` `MAX_STEP = 5` | 超过 5 步强制停，`status = truncated` |

## 2. 理论基准（KB 笔记口径）

- 七字段：`trace_id` / `step` / `model` / `prompt_version` / `prompt_tokens` / `completion_tokens` / `latency_ms`
- 出处：`~/KnowledgeBase/fde/FDE-运维01-可观测三件套与trace七字段.md`
- 出场标准：任何异常 **5 分钟**内定位到环节。
- 最要命的一句：**缺 `prompt_version`，就无法回答「上周改了 prompt 之后效果变差了吗」**。

## 3. 当前能力边界（如实写，未做的不粉饰）

- 已做：单次 run 内的步骤账（第几步、调了什么工具、耗时、累计 token）。
- **缺 4 项**：`trace_id`（跨步骤串不起来）、`model`、`prompt_version`、token 拆分（只记 `total_tokens`）。
- 自记落差：`t16/README.md:30`「只记了 `usage.total_tokens`（输入+输出合计），没拆 `prompt_tokens` / `completion_tokens`」。
- **未做**：降级埋点（T21 接这条线）、`tag` / 实验台账（W4 才有）。

## 4. 与其它周的接口

W2 给 `prompt_hash`；W4 要把 hash 与 trace 一起钉进 `tag`；T21 在 `step` 上补降级原因。

---

## 附：原始备注（本文件原有内容，保留不删）

```
w3的任务
完成 angent 的学习内容

##成本维护
```
