---
title: FDE-工程01-工具链四件套
tags: [fde, 工程, 工具链, uv, ruff, pydantic, 原子知识点]
updated_at: 2026-11-04
source: workbuddy
---

## 一句话
2026 年 Python 工程栈已经收敛，不要再纠结选型，直接照抄这四个。

## 四件套

| 工具 | 替代掉什么 | 为什么必须用 |
|---|---|---|
| **uv** | pip + venv + poetry + pyenv | 装依赖快一到两个数量级，自带 Python 版本管理和锁文件，一个替代四个 |
| **ruff** | flake8 + isort + black + pyupgrade | 一个命令完成格式化和静态检查，快到能挂在保存时自动跑 |
| **pytest** | unittest | 断言用原生 assert，fixture 组织数据，AI 项目要 mock 大量外部调用 |
| **pydantic** | 手写 dict 校验 | LLM 输出天生不可信，这是把它变成可信数据结构的唯一实用手段 |

## 起项目
```bash
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"   # Windows
uv init fde-rag --python 3.12
uv add fastapi "uvicorn[standard]" pydantic pydantic-settings httpx tenacity structlog
uv add --dev pytest pytest-cov pytest-asyncio ruff
uv run uvicorn app.main:app --reload
```

## 不要做的事
- 不要用 `pip install` 往全局环境装东西。
- 不要同时装 poetry 和 uv。
- 不要在项目里同时出现 `requirements.txt` 和 `pyproject.toml` 两套依赖 —— uv 用 `uv.lock` 锁定，把它提交到 Git。
- 指定 Python **3.12，别用 3.13 尝鲜**，部分库还没跟上。

## 出处
《FDE-12周转型教程》1.2；《FDE-12周逐日执行手册-融合版》W1 D1
