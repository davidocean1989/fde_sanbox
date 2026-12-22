---
title: FDE-工程03-pydantic边界校验
tags: [fde, 工程, pydantic, 边界校验, 原子知识点]
updated_at: 2026-11-04
source: workbuddy
---

## 一句话
LLM 应用的可靠性，本质上是「边界校验」的密度。模型的输出、客户上传的文件、外部 API 的返回，全都是不可信输入，pydantic 就是每道边界上的关卡。

## 为什么 Field 约束不能省
- `top_k` 不限上限，某个客户端传 `top_k=100000` 就能把向量库打挂 —— 这不是假设，是真实事故。
- `query` 不限长度，一条 2 万字的输入就能烧掉几毛钱。
- 凡是来自网络的数字和字符串，都要有边界。

## 典型模型
```python
class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=8, ge=1, le=50)
    mode: Literal["dense", "sparse", "hybrid"] = "hybrid"
    bbox: tuple[float, float, float, float] | None = None

    @field_validator("bbox")
    @classmethod
    def _check_bbox(cls, v):
        if v is None:
            return v
        minx, miny, maxx, maxy = v
        if minx >= maxx or miny >= maxy:
            raise ValueError("bbox 非法：min 必须小于 max")
        return v
```

## 时空字段要早早埋进模型
`region_code` / `bbox` / `captured_at` / `layer` / `scale` —— 第 6 周做检索过滤时直接用得上，后补会很痛苦。

## 出处
《FDE-12周转型教程》1.4；《FDE-12周逐日执行手册-融合版》W1 D4
