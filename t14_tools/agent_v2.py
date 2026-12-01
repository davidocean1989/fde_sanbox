"""四个设计决策
1. MAX_STEPS 硬上限：没有上限的 Agent 遇到「工具一直返回错误」会无限循环。真实事故里烧掉几百美元的案例很多。
2. 工具异常不抛出，转成字符串喂回去：Agent 需要「看到」错误才能自我修正，抛异常等于直接终止。
3. 结果截断到 4000 字符：某个工具返回一个 10 万字的表，一次就把上下文撑爆。
4. 走满步数要标记 truncated：这跟「正常结束」必须区分，否则你会把失败统计成成功。"""

import json

from config import SILICONFLOW_API_KEY, SILICONFLOW_BASE_URL, SILICONFLOW_MODEL_DEEPSEEK
from menu_v1 import TOOLS as MENU_V1
from menu_v2 import TOOLS as MENU_V2
from openai import OpenAI

QUESTIONS = [
    "地块图层有哪些字段？",
    "朝阳区的住宅地块有哪些？",
    "110105 有哪些工业用地？",
    "roads_2024 这个能查到什么？",
    "查一下朝阳的行政编码",
]


def main():
    client = OpenAI(api_key=SILICONFLOW_API_KEY, base_url=SILICONFLOW_BASE_URL)
    for menu_name, menu in [("v1", MENU_V1), ("v2", MENU_V2)]:
        for q in QUESTIONS:
            resp = client.chat.completions.create(
                model=SILICONFLOW_MODEL_DEEPSEEK,
                tools=menu,
                messages=[{"role": "user", "content": q}],
                tool_choice="auto",
            )
            tcs = resp.choices[0].message.tool_calls
            names = [tc.function.name for tc in (tcs or [])]
            print(menu_name, q, "->", names)


if __name__ == "__main__":
    main()
