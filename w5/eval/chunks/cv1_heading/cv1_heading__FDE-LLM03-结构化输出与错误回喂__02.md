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

