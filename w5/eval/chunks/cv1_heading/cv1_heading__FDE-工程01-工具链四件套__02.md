## 四件套

| 工具 | 替代掉什么 | 为什么必须用 |
|---|---|---|
| **uv** | pip + venv + poetry + pyenv | 装依赖快一到两个数量级，自带 Python 版本管理和锁文件，一个替代四个 |
| **ruff** | flake8 + isort + black + pyupgrade | 一个命令完成格式化和静态检查，快到能挂在保存时自动跑 |
| **pytest** | unittest | 断言用原生 assert，fixture 组织数据，AI 项目要 mock 大量外部调用 |
| **pydantic** | 手写 dict 校验 | LLM 输出天生不可信，这是把它变成可信数据结构的唯一实用手段 |

