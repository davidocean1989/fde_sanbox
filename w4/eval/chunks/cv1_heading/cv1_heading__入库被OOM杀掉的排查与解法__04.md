## 适用边界
- 小批量（几个片段）走 `docker compose run` 通常不会触发，所以这个坑不会在早期暴露。
- 入库后必须按命名空间数点数核对（Qdrant `points/count` 带 namespace 过滤），别只看那行日志。
- 若将来放大 compose 的内存上限，这条就要重新验证。
