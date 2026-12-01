"""四个设计决策
1. MAX_STEPS 硬上限：没有上限的 Agent 遇到「工具一直返回错误」会无限循环。真实事故里烧掉几百美元的案例很多。
2. 工具异常不抛出，转成字符串喂回去：Agent 需要「看到」错误才能自我修正，抛异常等于直接终止。
3. 结果截断到 4000 字符：某个工具返回一个 10 万字的表，一次就把上下文撑爆。
4. 走满步数要标记 truncated：这跟「正常结束」必须区分，否则你会把失败统计成成功。"""

import json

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
    truncated_count = 0
    stop_count = 0

    while step < MAX_STEPS:
        step += 1
        resp = client.chat.completions.create(
            model=model, tools=TOOLS, messages=message, tool_choice="auto"
        )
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
            stop_count = stop_count + 1
            break
        message.append(choice.message)
        for tc in choice.message.tool_calls:
            func_name = tc.function.name
            print("func_name:", func_name)
            args = json.loads(tc.function.arguments)  # 核心的代码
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

            message.append({"role": "tool", "tool_call_id": tc.id, "content": content})

    print("运行结束，status 状态是：", status)
    if status == "truncated":
        truncated_count = truncated_count + 1
    print("stop_count:", stop_count)
    print("truncated_count:", truncated_count)


def main():
    probe = "朝阳区的商业用地有哪些，展示给我看看"
    runmodel(SILICONFLOW_MODEL_DEEPSEEK, probe)


if __name__ == "__main__":
    main()
