## 那行关键代码
```python
chunks.append(Chunk(
    text=f"{title_path}\n{piece}" if title_path else piece,   # 标题路径拼正文
    ...
))
```
块不再「失去上下文」，embedding 的语义更完整；用户看到的引用也更有意义。**通常能把检索命中率提升 10–20%。**

