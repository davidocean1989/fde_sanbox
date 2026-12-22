## 不要做的事
- 不要用 `pip install` 往全局环境装东西。
- 不要同时装 poetry 和 uv。
- 不要在项目里同时出现 `requirements.txt` 和 `pyproject.toml` 两套依赖 —— uv 用 `uv.lock` 锁定，把它提交到 Git。
- 指定 Python **3.12，别用 3.13 尝鲜**，部分库还没跟上。

