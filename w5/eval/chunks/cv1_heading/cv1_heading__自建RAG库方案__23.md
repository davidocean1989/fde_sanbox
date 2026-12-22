# Claude 导出包
python3 scripts/ingest_ai_conversations.py ~/Downloads/claude-export --source claude --dry-run --stats
```

脚本已用构造样本验证：正确剔除被抛弃的分支与隐藏系统消息，保留多模态图片占位，自动打「含代码」「含清单」标签，按内容哈希去重。

### 建议的入库节奏

不要一次导三年的历史。先导**最近 3 个月 + 你明确记得有价值的老对话**，跑顺了再逐步扩。语料质量远比数量重要——**1000 条干净语料的检索体验，远好过 10000 条带噪声的**。

