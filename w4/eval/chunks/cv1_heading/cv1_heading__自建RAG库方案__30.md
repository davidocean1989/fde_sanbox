## D.5 Qdrant 小内存配置：先别急着开 on_disk

有个反直觉的事实：**起步阶段你根本不需要省内存**。

以 512 维为例：1 万片段的 float32 向量只有 **20MB**，加 HNSW 图也不到 30MB。就算 10 万片段也就 200MB。所以**默认配置（全内存）直接跑**，快且省心。

只有当 RSS 逼近 400MB 时，才按顺序开这三道开关：

```python
# 开关一：标量量化 int8（内存降 4x，配合 rescoring 精度损失极小）
client.update_collection("kb", quantization_config=models.ScalarQuantization(
    scalar=models.ScalarQuantizationConfig(type=models.ScalarType.INT8, always_ram=True)))

# 开关二：原始向量放磁盘，内存只留量化后的（再降一个数量级）
client.update_collection("kb", vectors_config=models.VectorParamsDiff(on_disk=True))

# 开关三：HNSW 图也放磁盘（最后手段）
# Qdrant 官方实测：100 万向量可以只用 135MB RAM，但查询延迟从毫秒级升到秒级
client.update_collection("kb", hnsw_config=models.HnswConfigDiff(on_disk=True))
```

> 开关三有个硬前提：**磁盘必须是本地 SSD**。官方数据很清楚——网络存储 6366 IOPS 时 300MB 内存只有 0.9 rps，换本地 SSD（183k IOPS）同样内存能到 13 rps，差 14 倍。轻量云的 SSD 够用，但别把数据目录挂到网络盘上。

