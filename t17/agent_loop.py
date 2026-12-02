"""MAX_STEPS：循环计数器，比如设 10 步，超了强制停。像跑步机的急停键——没它，模型能在"调工具→回填"里无限打转，白烧 token。
异常转字符串：工具抛异常别让它崩掉整个流程，把错误转成字符串塞回消息让模型看见。像客服不挂电话，把报错念给对方听，让他自己改口。
4000 截断：历史超 4000（按你笔记的单位口径）就把最旧的砍掉。行李超重，先扔最底下不重要的。
truncated 标记：砍的时候打标记，告诉模型"前面被截了一段"。贴个"内容不全"标签——否则它以为看全了，拿残缺信息瞎答。"""

""" trace的六要素
                    "step": step,
                    "tool_name": [],
                    "arguments": [],
                    "result": [],
                    "latency": latency_ms,
                    "tokens": cumulative_tokens,
                    """
import json
import time

from config import SILICONFLOW_API_KEY, SILICONFLOW_BASE_URL, SILICONFLOW_MODEL_DEEPSEEK
from impl import execute
from menu_v2 import TOOLS
from openai import OpenAI


def run_model(probe: str):
    client = OpenAI(api_key=SILICONFLOW_API_KEY, base_url=SILICONFLOW_BASE_URL)

    MAX_STEP = 5
    status = "truncated"
    step = 0
    message = [{"role": "user", "content": probe}]
    trace = []
    tokens = 0
    while step < MAX_STEP:
        step += 1
        start_ms = time.perf_counter()
        resp = client.chat.completions.create(
            model=SILICONFLOW_MODEL_DEEPSEEK,
            tools=TOOLS,
            messages=message,
            tool_choice="auto",
        )
        latency_ms = round((time.perf_counter() - start_ms) * 1000, 1)
        tokens = resp.usage.total_tokens + tokens
        if resp.choices[0].finish_reason == "stop":
            print("stop")
            status = "stop"
            trace.append(
                {
                    "step": step,
                    "tool_name": [],
                    "arguments": [],
                    "latency_ms": latency_ms,
                    "tokens": tokens,
                }
            )
            break

        message.append(resp.choices[0].message)

        tool_name_list = []
        arguments_list = []
        if resp.choices[0].message.tool_calls:
            for tc in resp.choices[0].message.tool_calls:
                func_name = tc.function.name
                func_args = json.loads(tc.function.arguments)  # 使用 json.loads
                func_id = tc.id
                content = ""
                try:
                    content = execute(func_name, func_args)
                except Exception as e:
                    content = str(e)

                if len(content) > 4000:
                    content = content[:4000]

                message.append(
                    {"role": "tool", "tool_call_id": func_id, "content": content}
                )
                tool_name_list.append(func_name)
                arguments_list.append(func_args)
        trace.append(
            {
                "step": step,
                "tool_name": tool_name_list,
                "arguments": arguments_list,
                "latency_ms": latency_ms,
                "tokens": tokens,
            }
        )
    return (status, trace)


def main():
    stop_count = 0
    truncated_count = 0
    probes = [
        "110105 的工业用地有哪些，展示给我看看",
        "朝阳区的商业用地有哪些，展示给我看看",
        "地块图层有哪些字段？",
        "朝阳区的住宅地块有哪些？",
        "110105 有哪些工业用地？",
        "roads_2024 这个能查到什么？",
        "查一下朝阳的行政编码",
    ]
    for probe in probes:
        status, trace = run_model(probe=probe)
        print("trace:", trace)
        if status == "stop":
            stop_count += 1
        elif status == "truncated":
            truncated_count += 1
    print("stop_count:", stop_count)
    print("truncated_count:", truncated_count)


if __name__ == "__main__":
    main()
