---
title: FDE-LLM03-结构化输出与错误回喂
tags: [fde, LLM, 结构化输出, pydantic, 重试, 原子知识点]
updated_at: 2026-11-04
source: workbuddy
---

## 一句话
永远不要相信模型输出的 JSON 是合法的，永远经过一次校验 + 一次修复重试。

## 核心技巧：把校验错误喂回去
```python
for attempt in range(max_repair + 1):
    raw = await llm.complete(messages, temperature=0)
    try:
        return schema.model_validate_json(_strip_fence(raw))
    except (ValidationError, json.JSONDecodeError) as e:
        messages += [
            {"role": "assistant", "content": raw},
            {"role": "user", "content": f"{RETRY_HINT}\n错误：{e}"},
        ]
```
模型看到具体的校验错误（如 `page: Input should be a valid integer`），修复成功率远高于你重新描述一遍任务。**这一步能把结构化输出成功率从 85% 拉到 98%。**

## 两个配套细节
- `_strip_fence`：去掉 ```json 代码块标记，并取第一个 `{` 到最后一个 `}` —— 有些模型会在 JSON 前后加解释。
- 埋点统计「修复了几次」：这个数字本身就是很好的面试素材。

## 温度
抽取 / 分类 / 结构化用 `temperature=0`。

## 出处
《FDE-12周转型教程》2.3；《FDE-12周逐日执行手册-融合版》W2 D4
