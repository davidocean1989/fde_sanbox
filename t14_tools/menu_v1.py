# 粗糙版

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_region_code",
            "description": "查询行政区相关信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "行政区名称",
                    },
                },
                "required": ["name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "query_parcels",
            "description": "查询地块相关信息。",
            "parameters": {
                "type": "object",
                "properties": {
                    "region": {
                        "type": "string",
                        "description": "行政区名称",
                    },
                    "land_use": {
                        "type": "string",
                        "enum": ["residential", "commercial", "industrial"],
                        "description": "用地类型",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "查询结果的输出限制",
                    },
                },
                "required": ["region"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "describe_layer",
            "description": "查询图层相关信息。",
            "parameters": {
                "type": "object",
                "properties": {
                    "layer_id": {
                        "type": "string",
                        "enum": ["parcels_2024", "roads_2024"],
                        "description": "图层id",
                    },
                },
                "required": ["layer_id"],
            },
        },
    },
]
