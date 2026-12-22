
# --- 备份到 R2 ---
restic -r s3:https://<acct>.r2.cloudflarestorage.com/rag-backup backup /srv/rag /srv/backup
restic -r s3:https://<acct>.r2.cloudflarestorage.com/rag-backup forget \
  --keep-hourly 24 --keep-daily 7 --keep-weekly 4 --keep-monthly 6 --prune

# --- 恢复演练（在临时机器） ---
restic -r s3:... restore latest --target /srv/rag
docker compose up -d
```

---

# 附录 C · 决策定稿与增补（2026-09-18）

## C.1 已定决策

| 项目 | 决策 |
|---|---|
| 称呼 | David / 威哥 |
| 服务器地域 | 中国香港 |
| 厂商 | **腾讯云轻量应用服务器（中国香港）** |
| RAG 框架 | **Dify** |
| 飞书同步 | **只同步索引到多维表格**，正文不进 Wiki |
| 敏感程度 | 含个人信息但非机密 → **命名空间隔离 + 自动脱敏** |

## C.2 厂商最终推荐：腾讯云轻量 · 中国香港

腾讯云和阿里云的香港轻量机价位接近，选腾讯云的三个具体理由：

1. **长期负载更友好** —— 阿里云轻量机是突发性能实例，持续跑 embedding 和定时入库会撞到 CPU 基线限频。你的场景是「长期跑 + 周期性批处理」，不是「低负载间歇访问」，这一条最伤。
2. **带宽与流量政策更清晰** —— 你的 MCP 请求极小，备份走对象存储不占这台机带宽，所以 3–5Mbps 完全够用。
3. 中文后台、微信/支付宝、客服响应快，境外节点常年有活动价。

**下单要点**
- 地域选「中国香港」，镜像选 **Ubuntu 22.04 或 24.04 LTS**
- 配置 **4 核 8G**，系统盘选 SSD，**不低于 120GB**
- 境外节点**不需要 ICP 备案**
- **先看清续费价再下单**——首购价和续费价经常差几倍
- 付款后立即**关闭自动续费**改用手动，避免忘记时被高价续订
