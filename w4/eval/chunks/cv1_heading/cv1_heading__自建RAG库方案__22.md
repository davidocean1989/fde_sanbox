## C.4 AI 对话内容入库（新增，重要）

你提到「跟各个 AI 沟通后很多数据内容都会在」——这是最有价值的一类语料，也是最容易做砸的一类。三个必须先解决的问题：

### 坑一：导出文件不是线性结构

ChatGPT 的 `conversations.json` 里 `mapping` 是**树**，不是列表。每次「重新生成」或「编辑后重发」，旧答案不会被覆盖，而是长出一个兄弟分支。**直接遍历 JSON 会把你所有丢弃过的答案、重复提问、走岔的分支全部灌进知识库**，而且看起来"没什么问题"，等你发现检索质量差时已经晚了。

正确做法：从 `current_node` 沿 `parent` 回溯到根再反转。已封装在脚本里。

### 坑二：必须按「会话」切片，不能按「单条消息」

按单条消息切，等于把上下文撕碎。`### 我：这个方案怎么样？` 这样一条孤立提问，检索出来毫无价值。

脚本按**整个会话**聚合，保留完整问答链，并带上标题、模型、时间、轮数作为元数据。

### 坑三：全量导入等于灌噪声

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

