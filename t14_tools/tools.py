"""五原则
原则	通俗比喻	具体约束
粒度适中	run_sql 是把整个厨房交给模型；query_parcels 是菜单上的固定套餐	参数 3–5 个，返回字段固定
幂等	查字典：查 1 次和查 5 次，那个字还是同一个解释	无时间戳、无随机数、无副作用
错误可读	不是"此路不通"，是"此路不通，请走 330106、330108"	错误信息带 ≥2 个可用值示例
返回有界	自助餐给盘子，不让搬走整个厨房	limit ≤ 50，返回 ≤ 4000 字符（跟 T15 截断对齐）
权限最小	访客门禁卡只能进客厅，进不了保险柜	3 个工具全 query/get/describe，零写操作
"""

import json

REGIONS = {
    "朝阳区": "110105",
    "海淀区": "110108",
    "西城区": "110102",
    "东城区": "110101",
}
REGION_EXAMPLES = ["110105 朝阳区", "110108 海淀区", "110102 西城区", "110101 东城区"]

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


def _dump(obj: dict):
    return json.dumps(obj, ensure_ascii=False)


# 行政名 -> 代码
def get_region_code(name):
    code = REGIONS.get(name)
    if code is None:
        return _dump(
            {
                "error": "未找到该行政区",
                "input": name,
                "available_examples": REGION_EXAMPLES,
            }
        )
    return _dump(
        {
            "name": name,
            "code": code,
            "level": "district",
            "parent": "北京市",
        }
    )


# 代码查地块
def query_parcels(region: str, land_use: str | None = None, limit: int = 50):
    limit = min(max(int(limit), 0), 50)

    if region not in PARCELS:
        return _dump(
            {
                "error": "未知的 region 代码",
                "input": region,
                "available_examples": list(PARCELS.keys()),
                "hint": "请先调用 get_region_code 把行政名换成代码",
            }
        )
    rows = PARCELS[region]
    if land_use is not None:
        if land_use not in VALID_LAND_USE:
            return _dump(
                {
                    "error": "未知的 land_use",
                    "input": land_use,
                    "available_example": VALID_LAND_USE,
                }
            )
        rows = [r for r in rows if r["land_use"] == land_use]
    total = len(rows)
    return _dump(
        {
            "region": region,
            "land_use": land_use,
            "total": total,
            "returned": min(total, limit),
            "parcels": rows[:limit],
        }
    )


def describe_layer(layer_id: str):
    layer = LAYERS.get(layer_id)
    if layer is None:
        return _dump(
            {
                "error": "未知的 layer_id",
                "input": layer_id,
                "available_example": LAYER_EXAMPLES,
            }
        )
    return _dump(layer)


DISPATCH = {
    "get_region_code": get_region_code,
    "query_parcels": query_parcels,
    "describe_layer": describe_layer,
}


def execute(tool_name: str, arguments: dict):
    fn = DISPATCH.get(tool_name)
    if fn is None:
        return _dump(
            {
                "error": "未知工具",
                "input": tool_name,
                "availabel_examples": list(DISPATCH),
            }
        )
    return fn(**arguments)


if __name__ == "__main__":
    print("=== 场景：用户问「朝阳区的住宅地块有哪些」 ===\n")
    # 第 1 步：名字 -> 代码。模型先调这个，因为 query_parcels 只认代码
    r1 = get_region_code("朝阳区")
    print("① get_region_code(朝阳区) ->", r1)
    code = json.loads(r1)["code"]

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
