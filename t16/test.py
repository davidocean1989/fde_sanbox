[
    {
        "step": 1,
        "tool_name": ["get_region_code"],
        "arguments": [{"name": "朝阳区"}],
        "result": [
            '{"name": "朝阳区", "code": "110105", "level": "district", "parent": "北京市"}'
        ],
        "latency": 2613.2,
        "tokens": 774,
    },
    {
        "step": 2,
        "tool_name": ["query_parcels"],
        "arguments": [{"region": "110105", "land_use": "commercial"}],
        "result": [
            '{"region": "110105", "land_use": "commercial", "total": 1, "returned": 1, "parcels": [{"id": "P-110105-0032", "area_mu": 8.0, "land_use": "commercial", "status": "待出让"}]}'
        ],
        "latency": 2767.7,
        "tokens": 838,
    },
]
