---
title: iPhone 代理客户端配置索引（Karing 与 sing-box MT）
tags: [vps, iOS, 索引, Karing, sing-box]
updated_at: 2026-10-26
source: workbuddy
---

## 结论先行

这台 VPS（搬瓦工洛杉矶）的 iPhone 客户端配置，完整内容在知识库的 **`secrets` 命名空间**里，
共三篇。本篇不含任何凭据，只做索引 —— 目的是让下次的 AI 会话知道「去哪找」，而不是重新探一遍服务器。

## 三篇的标题与检索词

| 要解决的问题 | 文档标题（`secrets` 命名空间） | 建议检索词 |
|---|---|---|
| 拿分享链接、核对参数 | iPhone 连 VPS 代理：凭据与两条分享链接 | `HY2 分享链接`、`Reality 公钥` |
| 用 Karing 连（图形化，最省事） | Karing 导入 iPhone：步骤、配置文件与排错 | `Karing 导入`、`karing-config.yaml` |
| 用 sing-box MT 连（内核最可信） | sing-box MT 配置：两份原生 JSON 全文 | `sing-box MT`、`singbox-config.json` |

检索方式：`search_knowledge` 带 `namespace=secrets`。

## 三条必须记住的结论（不含凭据）

1. **两条通道**：Hysteria2（UDP 8443，主力，弱网好）+ VLESS+Reality（TCP 443，备用，UDP 被封时靠它）。
2. **`flow` 必须留空** —— 这台服务端是 `flow=null` 模式，抄网上的 `xtls-rprx-vision` 会「连上但没流量」。
3. **不要开 `insecure` / `skip-cert-verify`** —— HY2 用的是 Let's Encrypt 真证书，链完整。

## 参数会不会过期

只在三种情况下需要重新取：服务端改了配置、证书到期（当前到期日 2027-01-24）、换了域名或 IP。
判断方法写在「凭据与两条分享链接」那篇的「下次要核对参数是否还新鲜」一节里，
关键一条：**比对凭据时用 sha256 前缀，不要用眼睛看字符串** —— 本机回显会改写某些字面量。

## 客户端选择的一句话结论

iPhone 上首选 **Karing**（免费、非国区 App Store、能直接吃 `hy2://` 与 `vless://`、有分流）；
想要信任链最短就用 **sing-box MT**（内核作者自己写的 GUI，但只吃原生 JSON）；
**Hiddify 不建议**（长期不更新、会丢弃订阅里的分流规则）。
