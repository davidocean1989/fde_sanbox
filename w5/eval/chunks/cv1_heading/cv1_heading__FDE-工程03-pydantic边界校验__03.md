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

