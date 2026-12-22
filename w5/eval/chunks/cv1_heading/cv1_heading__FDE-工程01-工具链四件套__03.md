## 起项目
```bash
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"   # Windows
uv init fde-rag --python 3.12
uv add fastapi "uvicorn[standard]" pydantic pydantic-settings httpx tenacity structlog
uv add --dev pytest pytest-cov pytest-asyncio ruff
uv run uvicorn app.main:app --reload
```

