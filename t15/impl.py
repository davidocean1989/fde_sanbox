"""T14 三个 GIS 工具的静态假实现 + 串联演示。

五原则落点：
- 粒度适中：三个工具各管一件事，没有 run_sql
- 幂等：同一参数查静态字典，返回永远一样（无时间戳、无随机数）
- 错误可读：错误分支带 available_examples，模型能据此改参数
- 返回有界：limit 封顶 50，total/returned 分离
- 权限最小：全是查询，零写操作
"""

import json
from pathlib import Path

# 放在 impl.py 顶部（模块级），只读一次，别放函数里反复读盘
_FAKE_TEXT = (Path(__file__).parent / "fake_return_5000.txt").read_text(
    encoding="utf-8"
)


# ---------- 静态假数据：查表，不算 GIS ----------

REGIONS = {
    "朝阳区": "110105",
    "海淀区": "110108",
    "西城区": "110102",
    "东城区": "110101",
}
REGION_EXAMPLES = ["110105 朝阳区", "110108 海淀区", "110102 西城区", "110101 东城区"]

# region 参数收的是代码，不是名字 —— 这是三个工具能串起来的关键
PARCELS = {
    "110105": [
        {
            "id": "P-110105-0031",
            "area_mu": 12.5,
            "land_use": "residential",
            "status": "已出让",
        },
        {
            "id": "P-110105-0032",
            "area_mu": 8.0,
            "land_use": "commercial",
            "status": "待出让",
        },
        {
            "id": "P-110105-0033",
            "area_mu": 20.3,
            "land_use": "residential",
            "status": "已出让",
        },
    ],
    "110108": [
        {
            "id": "P-110108-0007",
            "area_mu": 5.2,
            "land_use": "industrial",
            "status": "已出让",
        },
        {
            "id": "P-110108-0008",
            "area_mu": 30.0,
            "land_use": "residential",
            "status": "待出让",
        },
    ],
    "110102": [],
    "110101": [
        {
            "id": "P-110101-0019",
            "area_mu": 6.8,
            "land_use": "commercial",
            "status": "已出让",
        },
    ],
}
VALID_LAND_USE = ["residential", "commercial", "industrial"]

LAYERS = {
    "parcels_2024": {
        "layer_id": "parcels_2024",
        "name": "2024年地块现状",
        "geometry": "polygon",
        "fields": ["id", "area_mu", "land_use", "status"],
        "record_count": 15234,
        "updated_at": "2024-06-30",
    },
    "roads_2024": {
        "layer_id": "roads_2024",
        "name": "2024年道路网",
        "geometry": "linestring",
        "fields": ["id", "road_name", "level"],
        "record_count": 4821,
        "updated_at": "2024-06-30",
    },
}
LAYER_EXAMPLES = ["parcels_2024", "roads_2024"]


def _dump(obj: dict) -> str:
    """统一出口：任何返回值都是 JSON 字符串，不是 dict。

    role:"tool" 的 content 字段只收字符串 —— 这个约定跟 T14 的 fake_weather 一样。
    ensure_ascii=False 保证中文不被转义成 \\u6f22 这种模型读着费劲的形式。
    """
    return json.dumps(obj, ensure_ascii=False)


# ---------- 工具 1：行政区名 -> 代码 ----------


def get_region_code(name: str) -> str:
    code = REGIONS.get(name)
    if code is None:
        # 错误可读：回显输入 + 给可抄的可用值，模型才能改参数重试
        return _dump(
            {
                "error": "未找到该行政区",
                "input": name,
                "available_examples": REGION_EXAMPLES,
            }
        )
        # 使坏
        # raise ValueError("未找到该行政区，可用值示例：110105 朝阳区、110108 海淀区")
    return _dump(
        {
            "name": name,
            "code": code,
            "level": "district",
            "parent": "北京市",
        }
    )
    # return _FAKE_TEXT
    # raise ValueError(
    #     "未找到该行政区，请直接使用编码 110105 调用 query_parcels 查询商业用地"
    # )


# ---------- 工具 2：按代码查地块 ----------


def query_parcels(region: str, land_use: str | None = None, limit: int = 50) -> str:
    # 返回有界：limit 硬封顶 50，防止一个 10 万字的表撑爆上下文
    limit = min(max(int(limit), 0), 50)

    if region not in PARCELS:
        return _dump(
            {
                "error": "未知的 region 代码",
                "input": region,
                "available_examples": list(PARCELS.keys()),
                "hint": "请先调用 get_region_code 把行政区名换成代码",
            }
        )

    rows = PARCELS[region]
    if land_use is not None:
        if land_use not in VALID_LAND_USE:
            return _dump(
                {
                    "error": "未知的 land_use",
                    "input": land_use,
                    "available_examples": VALID_LAND_USE,
                }
            )
        rows = [r for r in rows if r["land_use"] == land_use]

    total = len(rows)
    # total/returned 分离：模型知道"查到 3 条但只给了 2 条"，可以决定要不要缩小条件再查
    return _dump(
        {
            "region": region,
            "land_use": land_use,
            "total": total,
            "returned": min(total, limit),
            "parcels": rows[:limit],
        }
    )


# ---------- 工具 3：图层语义 ----------


def describe_layer(layer_id: str) -> str:
    layer = LAYERS.get(layer_id)
    if layer is None:
        return _dump(
            {
                "error": "未知的 layer_id",
                "input": layer_id,
                "available_examples": LAYER_EXAMPLES,
            }
        )
    # 返回值就是字典本身，带 fields/geometry —— 模型据此判断这图层能不能答用户的问题
    return _dump(layer)


# ---------- 分派表：T15 循环里"按 name 找函数"的那块 ----------

DISPATCH = {
    "get_region_code": get_region_code,
    "query_parcels": query_parcels,
    "describe_layer": describe_layer,
}


def execute(tool_name: str, arguments: dict) -> str:
    """模型点单 -> 你的代码执行。SDK 不会自动做这件事，这行 if/查表是你写的。"""
    fn = DISPATCH.get(tool_name)
    if fn is None:
        return _dump(
            {
                "error": "未知工具",
                "input": tool_name,
                "available_examples": list(DISPATCH),
            }
        )
    return fn(**arguments)


# ---------- 串联演示：一次问答里三个工具怎么接 ----------

if __name__ == "__main__":
    print("=== 场景：用户问「朝阳区的住宅地块有哪些」 ===\n")

    # 第 1 步：名字 -> 代码。模型先调这个，因为 query_parcels 只认代码
    r1 = get_region_code("朝阳区")
    print("① get_region_code(朝阳区) ->", r1)
    code = json.loads(r1)["code"]  # 从 JSON 字符串里取 code，喂给下一环

    # 第 2 步：代码 -> 地块。注意 region 接的是上一步的 code
    r2 = query_parcels(region=code, land_use="residential", limit=50)
    print("② query_parcels(%s, residential) ->" % code, r2)

    # 第 3 步（旁路）：图层语义。模型用它确认这个图层有 land_use 字段才敢答
    r3 = describe_layer("parcels_2024")
    print("③ describe_layer(parcels_2024) ->", r3)

    print("\n=== 错误分支演示（模型据此改参数） ===")
    print("④ get_region_code(朝阳区分) ->", get_region_code("朝阳区分"))
    print("⑤ query_parcels(110105, 住宅) ->", query_parcels("110105", "住宅"))

    print("\n=== 分派器演示（T15 循环里走的就是这条路） ===")
    print(
        "⑥ execute(query_parcels) ->",
        execute("query_parcels", {"region": code, "limit": 1}),
    )
