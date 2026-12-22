## 实现要点（Qdrant）
`Filter(must=[FieldCondition(key="region_code", match=MatchText(text="3301")), FieldCondition(key="captured_at", range=DatetimeRange(gte="2024-01-01T00:00:00Z"))])`；bbox 相交判定需要地理索引，小数据量可用 payload 数值范围近似（`bbox_maxx >= minx` 且 `bbox_minx <= maxx`）。

