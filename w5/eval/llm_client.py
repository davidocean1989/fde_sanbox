"""llm_client.py -- W5 真 LLM 客户端，沿用 W2 contracts.py 的 LLMResult 契约。

调用方只需注入 llm_complete(messages, temperature=0) -> LLMResult，
judge_pipe.py / faithfulness.py 一行不用改。

模型默认 deepseek-ai/DeepSeek-V3（SiliconFlow）；密钥从项目根目录 .env 读取，
代码里不出现明文。每次调用写入 CALL_LOG，便于统计 token 与延迟。
"""
import os
import sys
import time
from pathlib import Path

from openai import AuthenticationError, OpenAI

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "w2") not in sys.path:
    sys.path.insert(0, str(ROOT / "w2"))
from contracts import LLMResult, Usage  # noqa: E402

DEFAULT_MODEL = "deepseek-ai/DeepSeek-V3"
CALL_LOG: list[dict] = []


def _load_env_file() -> None:
    env_path = ROOT / ".env"
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


_load_env_file()
_API_KEY = os.getenv("SILICONFLOW_API_KEY")
if not _API_KEY:
    raise RuntimeError("SILICONFLOW_API_KEY 未设置，请在项目根目录 .env 中配置")
_BASE_URL = os.getenv("SILICONFLOW_BASE_URL", "https://api.siliconflow.cn/v1")
_client = OpenAI(api_key=_API_KEY, base_url=_BASE_URL)


def llm_complete(
    messages: list[dict], temperature: float = 0, model: str | None = None
) -> LLMResult:
    """真调用。签名兼容 judge_pipe.py 的注入点：llm_complete(messages, temperature=0)。"""
    model_name = model or DEFAULT_MODEL
    started = time.perf_counter()
    try:
        resp = _client.chat.completions.create(
            model=model_name,
            messages=messages,
            temperature=temperature,
            max_tokens=1024,
            extra_body={"enable_thinking": False},
        )
    except AuthenticationError as e:
        raise RuntimeError(
            "SiliconFlow 鉴权失败（401 Token is invalid）：.env 中的 SILICONFLOW_API_KEY "
            "已失效。请到 cloud.siliconflow.cn 控制台重新生成 key 并替换 .env 后重跑。"
        ) from e
    choice = resp.choices[0] if resp.choices else None
    content = (choice.message.content or "") if choice else ""
    u = resp.usage
    usage = (
        Usage(
            prompt_tokens=getattr(u, "prompt_tokens", None),
            completion_tokens=getattr(u, "completion_tokens", None),
            total_tokens=getattr(u, "total_tokens", None),
            raw=u.model_dump() if hasattr(u, "model_dump") else None,
        )
        if u is not None
        else None
    )
    result = LLMResult(
        content=content,
        usage=usage,
        latency_ms=round((time.perf_counter() - started) * 1000, 1),
        model=resp.model or model_name,
        finish_reason=choice.finish_reason if choice else None,
    )
    CALL_LOG.append(
        {
            "model": result.model,
            "latency_ms": result.latency_ms,
            "prompt_tokens": usage.prompt_tokens if usage else None,
            "completion_tokens": usage.completion_tokens if usage else None,
            "finish_reason": result.finish_reason,
            "content": content,
        }
    )
    return result


if __name__ == "__main__":
    res = llm_complete(
        [
            {"role": "system", "content": "只输出 JSON 本体：{\"supported\": true}"},
            {"role": "user", "content": "<context> = [1] 阈值 0.8。\n<claim> = 阈值是 0.8[1]"},
        ],
        temperature=0,
    )
    print("model:", res.model, "| latency_ms:", res.latency_ms, "| usage:", res.usage)
    print("content:", res.content)
