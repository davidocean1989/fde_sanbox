
对话记录里大部分是寒暄、随手试探、一次性查询。先粗筛（默认丢弃 < 400 字符的会话），更重要的是建立沉淀筛选习惯：

- **值得入库**：技术方案、决策过程、学习笔记、踩坑记录、你让 AI 写过的长文档
- **不值得**：打招呼、闲聊、一次性查询、纯信息查询

更精细的判定可以后续用一个便宜的模型批量打分，或靠你在 ChatGPT 里手动重命名标题来标记。

### 使用方法

```bash
# 1) 先在 ChatGPT 里导出：Settings → Data controls → Export data
# 2) 永远先看统计，别急着导入
python3 scripts/ingest_ai_conversations.py ~/Downloads/chatgpt-export --dry-run --stats

# 3) 调阈值后再落盘（md 可直接拖进 Dify 知识库）
python3 scripts/ingest_ai_conversations.py ~/Downloads/chatgpt-export \
    --min-chars 600 -o conversations.jsonl --md-dir ./conversations_md

# 4) 个人隐私内容
python3 scripts/ingest_ai_conversations.py ~/Downloads/chatgpt-export \
    --namespace personal --redact -o conversations_personal.jsonl

# Claude 导出包
python3 scripts/ingest_ai_conversations.py ~/Downloads/claude-export --source claude --dry-run --stats
```

脚本已用构造样本验证：正确剔除被抛弃的分支与隐藏系统消息，保留多模态图片占位，自动打「含代码」「含清单」标签，按内容哈希去重。

### 建议的入库节奏

不要一次导三年的历史。先导**最近 3 个月 + 你明确记得有价值的老对话**，跑顺了再逐步扩。语料质量远比数量重要——**1000 条干净语料的检索体验，远好过 10000 条带噪声的**。

## C.5 知识库成长路线

你说「随着内容越来越多，存的东西肯定会越来越多」——这里给一张对照表，让你知道什么时候该操心、什么时候不用管。

以 **bge-m3（1024 维）** 为基准：

| 片段数 | 原始向量 (float32) | 标量量化后 RAM | 二值量化后 RAM | 4C8G 够不够 |
