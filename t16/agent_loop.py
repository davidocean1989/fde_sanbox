"""四个设计决策
1. MAX_STEPS 硬上限：没有上限的 Agent 遇到「工具一直返回错误」会无限循环。真实事故里烧掉几百美元的案例很多。
2. 工具异常不抛出，转成字符串喂回去：Agent 需要「看到」错误才能自我修正，抛异常等于直接终止。
3. 结果截断到 4000 字符：某个工具返回一个 10 万字的表，一次就把上下文撑爆。
4. 走满步数要标记 truncated：这跟「正常结束」必须区分，否则你会把失败统计成成功。"""

import json
import time

from config import SILICONFLOW_API_KEY, SILICONFLOW_BASE_URL, SILICONFLOW_MODEL_DEEPSEEK
from impl import execute
from menu_v2 import TOOLS
from openai import OpenAI


def runmodel(model: str, probe: str):
    client = OpenAI(api_key=SILICONFLOW_API_KEY, base_url=SILICONFLOW_BASE_URL)
    message = [{"role": "user", "content": probe}]

    step = 0
    MAX_STEPS = 5
    status = "truncated"
    trace = []
    cumulative_tokens = 0
    while step < MAX_STEPS:
        step += 1
        start_ms = time.perf_counter()
        resp = client.chat.completions.create(
            model=model, tools=TOOLS, messages=message, tool_choice="auto"
        )
        latency_ms = round((time.perf_counter() - start_ms) * 1000, 1)
        cumulative_tokens = cumulative_tokens + resp.usage.total_tokens
        choice = resp.choices[0]
        finish_reason = choice.finish_reason
        print("第", step, "轮:")
        print("finish_reason: ", finish_reason)
        print(
            "messages的长度：", len(message), "message[-1]的类型：", type(message[-1])
        )
        print("messages:", message)
        if finish_reason == "stop":
            status = "stop"
            print("stop，对应的choice.message.content是", choice.message.content)

            trace.append(
                {
                    "step": step,
                    "tool_name": [],
                    "arguments": [],
                    "result": [],
                    "latency": latency_ms,
                    "tokens": cumulative_tokens,
                }
            )
            break
        message.append(choice.message)
        func_name_list = []  # 存储函数名
        arguments_list = []  #   参数列表
        result_list = []  # result返回值列表
        if choice.message.tool_calls:
            for tc in choice.message.tool_calls:
                func_name = tc.function.name
                func_name_list.append(func_name)  # 函数名添加
                print("func_name:", func_name)
                args = json.loads(tc.function.arguments)  # 核心的代码
                arguments_list.append(args)  # 添加参数
                print("args:", args)
                content = ""
                try:
                    content = execute(func_name, args)  # 核心的代码
                except Exception as e:  # 做一个 异常转字符串

                    content = json.dumps(str(e), ensure_ascii=False)
                    print(
                        " Exception：execute(func_name, args) 抛异常了，content 内容为：",
                        content,
                    )

                if len(content) > 4000:
                    print("截断前长度：", len(content))
                    content = content[:4000]  ## 设定截断 4000 字符
                    print("截断后长度：", len(content))
                result_list.append(content)  # 返回结果加到 result_list里
                message.append(
                    {"role": "tool", "tool_call_id": tc.id, "content": content}
                )

        trace.append(
            {
                "step": step,
                "tool_name": func_name_list,
                "arguments": arguments_list,
                "result": result_list,
                "latency": latency_ms,
                "tokens": cumulative_tokens,
            }
        )

    print("运行结束，status 状态是：", status)
    print("最终的 trace的情况如下：", trace)
    return status


def main():
    truncated_count = 0
    stop_count = 0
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
        status = runmodel(SILICONFLOW_MODEL_DEEPSEEK, probe)
        if status == "truncated":
            truncated_count = truncated_count + 1
        elif status == "stop":
            stop_count = stop_count + 1
    print("stop_count:", stop_count)
    print("truncated_count:", truncated_count)


if __name__ == "__main__":
    main()
