# W4 · 版本护栏登记（T04）

> 这份 README 回答三个问题：W4 的评测数字认哪版 prompt、挂哪条 trace、每组数写成什么格式。
> 它是**索引，不是源码**：W4 不新增代码护栏，只把 W2/W3 已存在的护栏登记成可查位置，并定下周六起生效的记录规则。
> 下列行号与数值已于 2026-12-04 在本机逐条复核（复核命令见 §6）。

## 0. 本周状态（先看清有什么、没什么）

| 目录 | 内容 | 状态 |
|---|---|---|
| `w4/data/` | 38 篇真实 KB 语料（HT 16 / H 8 / T 8 / h浅 6） | ✅ T03 收口，选型见 `notes/语料选型清单.md` |
| `w4/notes/` | 3 项：语料选型清单、T04 教程（md）、教程打印版（docx） | ✅ |
| `w4/eval/` | 空目录 | ⏳ 周六落实验台账 |
| `w4/retrieval/` | 空目录 | ⏳ 周六放切分 / 检索实验 |
| `w4/README.md` | 本文件 | ✅ T04 收口 |

一眼可读：**W4 本周没有产出新代码，产出的是「可查性」**。护栏早已在 `.py` 里，本文件负责让「打开 README 就能查」成为可能。

## 1. 护栏登记（引用，不复制实现）

| 护栏 | 解决什么问题 | 引用位置 | 口径（具体值） |
|---|---|---|---|
| Prompt 版本指纹（W2） | 认出这组数用哪版 prompt | `w2/prompts.py:100` / `:103` / `:107` | `sha256(文本)[:8]`：`b0c05f21`（868）、`4f04ed8d`（64）、**`26c5fc13`（1844，当前生效）** |
| 结果行带版本（W2） | 每行结果自带指纹，不靠人记 | `w2/pipeline.py:45` 定义，`:119` / `:135` 两出口 | `Result.prompt_hash: str`，成功 / 失败都写 `SYSTEM_PROMPT_HASH` |
| 控制变量校验（W2） | 四档温度必须落在同一版 prompt | `w2/temperature.py:156` | `prompt_hashes` 聚成集合，集合大小应恒为 1 |
| Trace 步骤账（W3） | 慢在哪一步、错在哪一环 | `t16/agent_loop.py:23` 建，`:45` / `:88` 追加 | **6 字段**：`step` / `tool_name` / `arguments` / `result` / `latency` / `tokens` |
| 第二入口（W3） | t17 复用同一套埋点 | `t17/agent_loop.py:30` 建，`:46` / `:80` 追加 | **实际 5 字段**：`step` / `tool_name` / `arguments` / `latency_ms` / `tokens`（**无 `result`**） |
| 循环急停（W3） | 防模型在「调工具 → 回填」里无限打转 | `t17/agent_loop.py` `MAX_STEP = 5` | 超过 5 步强制停，`status = truncated` |
| **Tag 记录规则（W4 新增，无代码）** | 把上面两项钉到每组数字上 | **本文件 §3** | 六字段一行，缺任一标识该组数字作废 |

⚠️ 最后一行的「引用位置」列写的是「本文件 §3」——W4 的护栏是**文档规则**，没有 `.py`。把它登记进表，才能回答「这组数对应哪版 prompt、哪个 trace」。

## 2. 理论基准与考核口径

- Trace 七字段（KB 口径）：`trace_id` / `step` / `model` / `prompt_version` / `prompt_tokens` / `completion_tokens` / `latency_ms`
- 出处：`~/KnowledgeBase/fde/FDE-运维01-可观测三件套与trace七字段.md`
- 出场标准：任何异常 **5 分钟**内定位到环节。
- 台账盖章位：`FDE-评测06-eval进CI与报告七节.md:13` 的 `report = {"tag": tag, "n": len(data), ...}`。
- T04 考核：**合上终端能口述**「这组数对应哪版 prompt、哪个 trace」。

## 3. 实验记录格式（周六起生效，本节是 W4 的护栏本体）

> 规则：周六起每跑一组实验，数字旁必须同时带以下六个标识；**缺任一标识，该组数字作废**。
> 数值留空不是漏写——实验没跑就不写数字，护栏文档里不放假设值。

```
recall@5=____ | mrr=____ | prompt_hash=26c5fc13 | trace_id=— | chunk_ver=____ | run_tag=____
```

| 字段 | 谁给 | 现在有没有 | 说明 |
|---|---|---|---|
| `recall@5` / `mrr` | 实验算出来 | ❌ 未跑 | 周六手写实现后才有值 |
| `prompt_hash` | W2 自动算 | ✅ `26c5fc13` | 抄 `w2/prompts.py:107`，**不手填、不猜** |
| `trace_id` | W3 应采集 | ❌ **不存在** | 如实写 `—`，**不许编一个** |
| `chunk_ver` | 人起名字 | 未定 | 周六定，如 `cv1_heading` = 切分策略版本 |
| `run_tag` | 人起名字 | 未定 | 周六定，如 `20261206_a` = 日期 + 当日序号 |

台账一行一组，落在 `w4/eval/`。W5 起在报告入口加卡口：缺标识的数字不进报告。

**为什么 tag 不能自动生成**：hash 是**算**出来的（sha256 确定性函数）、trace 是**采**出来的（运行时 append），两者都能自动；tag 是「给这次运行起名字」，机器不知道你想叫 `cv1_heading` 还是 `run_1206` —— 必须先由人定命名规则，之后才谈自动化。这就是「引水」的第①步：水（hash / trace）已在渠里，本节先把沟开出来（定格式），周六再放水（填值）。

## 4. 当前能力边界（如实写，未做的不粉饰）

- 已做：38 篇真实语料入沙盒、W2/W3 护栏位置可查、六字段记录格式已定死。
- **未做**：`recall_at_k` / `mrr` 手写实现、30 条标注集（T18）、切分对比（T19）、实验台账（周六）、`trace_id` 字段、`tag` 的任何代码、降级埋点（T21）。
- 边界一句话：**本周登记规则，不产出数字**。周六之前 `w4/eval/` 应当为空。

## 5. 已知坑（登记时一并带走）

| 来源 | 坑 |
|---|---|
| `w2/实验总结.md:246`（P2） | 三个 hash 常量共存且名字不带版本前缀 → 只写「有版本号」等于没登记，必须写具体 8 位值 |
| `w2/config.py:92` | 重复定义 `SYSTEM_PROMPT`（1845 字符，多一个句号），`main.py` 用这份却**没算 hash** → 抄错版本会让整组数认错爹 |
| 行号漂移 | `实验总结.md:245` 记的是 `config.py:75`，实测为 `:92` → 旧文档行号不可照抄，登记前必须复核 |
| W3 落差 | 理论 7 字段、t16 实落 6、t17 实落 5（文档字符串写「六要素」但实现无 `result`）→ README 按**实现**写，不按理论写 |
| 通用坑 | 把没做的写成做了（与「一致率不是准确率」同类错误）→ `trace_id` 写 `—`，不写假值 |

## 6. 怎么验证它还在（不读源码）

- 口述：当前 prompt 是 `26c5fc13`（1844 字符）；trace 是 t16 六字段 / t17 五字段；`trace_id` 尚无；周六每行带六个标识。
- 复核命令（行号变了就说明文档该更新了）：

```bash
grep -n "SYSTEM_PROMPT_HASH = " ~/github_repo/fde_sanbox/w2/prompts.py
grep -n "prompt_hash=SYSTEM_PROMPT_HASH" ~/github_repo/fde_sanbox/w2/pipeline.py
grep -n "trace.append" ~/github_repo/fde_sanbox/t16/agent_loop.py ~/github_repo/fde_sanbox/t17/agent_loop.py
ls ~/github_repo/fde_sanbox/w4/data/*.md | wc -l    # 应得 38
```

## 7. 与其它周的接口

W2 给 `prompt_hash` → W3 给 `step` / `trace` → **W4 把两者钉进 tag（本文件 §3）** → W5 用这组带标识的数做回归基线 → T21 在 `step` 上补降级原因：`retrieve` / `rerank` / `generate` 任一步退次优时留痕，否则「MRR 掉了」会被误判成切分策略烂。

同一条链，五个环节，缺一节数字就无主。
