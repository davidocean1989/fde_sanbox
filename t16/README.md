# T16 · 手写 Agent 循环

一个 `while` 循环跑通「调用 → 有 tool_calls 就执行 → 结果回传 → 再调用」，不借助任何 Agent 框架。

## 四个设计决策

| 决策 | 位置 | 作用 |
|---|---|---|
| MAX_STEPS 硬上限 | `runmodel` 里的 `while step < MAX_STEPS` | 工具一直报错时最多跑 5 轮，防止无限循环烧钱 |
| 异常转字符串 | 调 `execute` 的 `try/except`，`content = json.dumps(str(e), ...)` | 错误回传进 messages，模型能看见才能自修正；`raise` 会终止循环 |
| 结果截断 4000 字符 | `if len(content) > 4000: content = content[:4000]` | 防止某个工具返回 10 万字的表撑爆上下文 |
| truncated 单独计数 | `status` 初值 `"truncated"`，正常 stop 才改；`main` 汇总计数 | 走满步数和正常结束必须分开统计，否则把失败算成成功 |

## 成本护栏

### 参数

- **MAX_STEPS = 5**（硬上限）
- **单次 token 增量 ≈ 850**：来源为下方 6 个 probe 的 trace，逐次差分 `usage.total_tokens` 得到 770 / 838 / 989 等，取中位附近。注意这是**增量**，不是累计值——累计值（如 2601）代进公式会把上限虚高一倍。
- **单价来源**：SiliconFlow 控制台 → 模型价格页 → `deepseek-ai/DeepSeek-V3`。联网报价互相矛盾（¥2/¥8、$0.25/$1、¥2/¥2 都出现过），**以你账号后台实显为准**，别抄文章快照。

### 单价（待填）

- 输入单价 A = ______ 元 / 百万 token
- 输出单价 B = ______ 元 / 百万 token
- 查询日期：______

### 最坏账单

当前 trace 只记了 `usage.total_tokens`（输入+输出合计），没拆分 `prompt_tokens` / `completion_tokens`，所以先用**保守上限**：把 850 全按输出单价算。

```
最坏 = MAX_STEPS × 单次增量 × 输出单价 / 1e6
     = 5 × 850 × B / 1e6
     = ______ 元 / 任务
```

精确版（补记 `usage.prompt_tokens` 和 `usage.completion_tokens` 后可算，W7 成本对比要用）：

```
最坏 = MAX_STEPS × (单次输入token × A + 单次输出token × B) / 1e6
```

### 复算校验

把 A、B 填进去，算出的数字和上面一致才算数。单价没写来源、或对不上，就是拍脑袋。

### truncated 单独计数

`status` 初值设为 `"truncated"`，只有 `finish_reason == "stop"` 才改成 `"stop"`。`main` 里按返回的 `status` 分别累加 `stop_count` / `truncated_count`。一次任务最多计一次 truncated，且 truncated 不混入成功统计。

## 实测数据

6 个 probe 全部正常结束：`stop_count: 6`，`truncated_count: 0`。每步 token 增量 770–1055，平均约 850。

**待补的验收项**（T16 习题）：

- [ ] 制造一次可读错误 → 模型改参重试成功，trace 里能指认第 k 步
- [ ] `MAX_STEPS=1` 跑一次，验证 truncated 计数被触发
- [ ] 工具永远返回错误 + `MAX_STEPS=5` 跑一次，验证循环被拦住而不崩
- [ ] 填上单价 A/B，算出最坏金额
