## 三条必须记住的结论（不含凭据）

1. **两条通道**：Hysteria2（UDP 8443，主力，弱网好）+ VLESS+Reality（TCP 443，备用，UDP 被封时靠它）。
2. **`flow` 必须留空** —— 这台服务端是 `flow=null` 模式，抄网上的 `xtls-rprx-vision` 会「连上但没流量」。
3. **不要开 `insecure` / `skip-cert-verify`** —— HY2 用的是 Let's Encrypt 真证书，链完整。

