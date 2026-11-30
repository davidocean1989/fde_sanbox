"""四个设计决策
1. MAX_STEPS 硬上限：没有上限的 Agent 遇到「工具一直返回错误」会无限循环。真实事故里烧掉几百美元的案例很多。
2. 工具异常不抛出，转成字符串喂回去：Agent 需要「看到」错误才能自我修正，抛异常等于直接终止。
3. 结果截断到 4000 字符：某个工具返回一个 10 万字的表，一次就把上下文撑爆。
4. 走满步数要标记 truncated：这跟「正常结束」必须区分，否则你会把失败统计成成功。"""

from config import SILICONFLOW_API_KEY, SILICONFLOW_BASE_URL, SILICONFLOW_MODEL_DEEPSEEK
from openai import OpenAI


def runmodel(model: str, probe: str):
    client = OpenAI(api_key=SILICONFLOW_API_KEY, base_url=SILICONFLOW_BASE_URL)
    message = [{"role", "user", "content", probe}]

    tool_calls_id = None
    step = 0
    MAX_STEPS = 5
    status = "truncated"

    while step < MAX_STEPS:
        step += 1
        resp = client.chat.completions.create(
            model=model, tools=TOOLS, messages=message, tool_choice="auto"
        )
