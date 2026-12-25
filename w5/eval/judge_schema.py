"""judge_schema.py -- 纯校验层：不可信 JSON 字符串 -> 可信对象 或 ParseError。

不碰网络、不碰 messages、不写文件；语义对错由 faithfulness.py 负责。
"""
import json

from pydantic import BaseModel, ConfigDict, ValidationError


_KIND = {
    "json_invalid": "syntax",   # 围栏 / 单引号 / 尾逗号 / 解释文字 / 空串
    "missing": "missing",       # 缺字段
    "bool_type": "type",        # strict=True: "true" 不能当 bool
    "string_type": "type",      # strict=True: 数字等不能当 str
    "list_type": "type",        # strict=True: 单条字符串不能当 list
    "bool_parsing": "type",
    "string_parsing": "type",
}


class ParseError(Exception):
    """输出未通过结构校验；kind 决定回喂时给模型看什么提示。"""

    def __init__(self, kind: str, message: str):
        super().__init__(message)
        self.kind = kind
        self.message = message


class DecomposeOutput(BaseModel):
    """DECOMPOSE_SYSTEM_PROMPT 的输出契约。空列表是合法结构，语义判 0.0 归 faithfulness.py。"""

    model_config = ConfigDict(strict=True)
    claims: list[str]


class JudgeOutput(BaseModel):
    """JUDGE_SYSTEM_PROMPT 的输出契约。strict=True 拦下字符串 "true"。"""

    model_config = ConfigDict(strict=True)
    supported: bool


def parse_json(raw: str, model: type[BaseModel]) -> BaseModel:
    """唯一信任转换入口：raw -> model 实例；失败抛 ParseError，绝不返回 None。"""
    cleaned = _strip_fence(raw)
    try:
        return model.model_validate_json(cleaned)
    except ValidationError as e:
        errs = e.errors()
        code = errs[0]["type"] if errs else "unknown"
        raise ParseError(_KIND.get(code, "type"), str(e)) from e


# 去除fence
def _strip_fence(text: str):
    for start, ch in enumerate(text):
        if ch not in "{[":
            continue
        candidate = _scan_json(text, start)
        if candidate is None:
            continue
        try:
            json.loads(candidate)
        except json.JSONDecodeError:
            continue
        return candidate
    return text.strip()


def _scan_json(text: str, start: int):
    """从 start 处的{或[出发配平括号，返回候选串；配不平返回 None"""
    stack = []  # 管括号配平
    in_string = False  # in_string 当前是否在引号里
    escaped = False  # 上一个字符是不是反斜杠
    for i in range(start, len(text)):
        ch = text[i]
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            continue
        if ch == '"':
            in_string = True
        elif ch in "{[":
            stack.append(ch)
        elif ch in "}]":
            if not stack:
                return None
            if (stack.pop(), ch) not in (
                ("{", "}"),
                ("[", "]"),
            ):  # stack.pop()是取出最后一个元素，让其与 ch 配对成{}或者[]
                return None
            if not stack:
                return text[start : i + 1]
    return None


if __name__ == "__main__":
    # 案例 1：围栏包裹的合法 JSON -> 模型对象
    r1 = parse_json('```json\n{"supported": true}\n```', JudgeOutput)
    assert isinstance(r1, JudgeOutput) and r1.supported is True
    print("案例1 围栏JSON:", r1.model_dump())

    # 案例 2：strict=True 拦下字符串 "true" -> ParseError(type)
    try:
        parse_json('{"supported": "true"}', JudgeOutput)
        raise AssertionError("应抛 ParseError")
    except ParseError as e:
        assert e.kind == "type", e.kind
        print("案例2 字符串true:", e.kind, "|", e.message.splitlines()[0])

    # 案例 3：空 claims 是合法结构 -> DecomposeOutput(claims=[])
    r3 = parse_json('{"claims": []}', DecomposeOutput)
    assert isinstance(r3, DecomposeOutput) and r3.claims == []
    print("案例3 空claims:", r3.model_dump())

    # 补充：解释文字 + 围栏 + 多字段噪声
    r4 = parse_json('好的，结果如下：\n```json\n{"claims": ["阈值是 0.8[1]", "共 30 条样本[2]"]}\n```', DecomposeOutput)
    assert len(r4.claims) == 2
    print("案例4 带解释文字:", r4.model_dump())

    # 补充：缺字段 -> missing
    try:
        parse_json('{"supported": true, "extra": 1}', DecomposeOutput)
    except ParseError as e:
        assert e.kind == "missing" or e.kind == "type", e.kind
        print("案例5 缺字段:", e.kind)
