TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_region_code",
            "description": "查询指定行政区的行政编码，给后续query_parcels提供region行政编码调用。非行政区不得使用，错误输入会返回'未找到该行政区'的提示信息。字段[name]为行政区域中文名，必填项。示例：用户问[我所处的朝阳区的商业用地有哪些]时，[name]填写'朝阳区'",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "行政区中文名，例如：朝阳区，东城区。不要填省份或者国家",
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
            "description": "查询行政区内的满足指定土地使用状况的地块，承接get_region_code的结果。"
            "非住宅用地(residential),商业用地(commercial),工业用地(industrial)不可用，错误输入会返回:'未知的 land_use'。字段[region]为行政编码，从get_region_code获得，必填项。[land_use]是土地使用状况，包含'residential', 'commercial', 'industrial'三类，非必填项，默认为 None，即不筛选。[limit]是限制查询输出，默认为 50 条记录，非必选项。示例：用户问[我所处的朝阳区的商业用地有哪些]时，[land_use]填写'commercial'",
            "parameters": {
                "type": "object",
                "properties": {
                    "region": {
                        "type": "string",
                        "description": "行政编码，例如'110105',从get_region_code获得",
                    },
                    "land_use": {
                        "type": "string",
                        "enum": ["residential", "commercial", "industrial"],
                        "description": "土地使用状况，分为住宅用地，商业用地，工业用地三类。不要填写非此三类的用地。",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "地块查询结果的输出限制，默认为 50。",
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
            "description": "",
            "parameters": {
                "type": "object",
                "properties": {
                    "layer_id": {"type": "string", "description": ""},
                },
                "required": ["layer_id"],
            },
        },
    },
]
