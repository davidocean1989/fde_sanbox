## 第三步：装令牌保活

```bash
cd zfc-finance
./install-keepalive.sh
```

装完 launchd 每 6 小时自动续期一次，7 天的 refresh token 会一直顺延，**不用再每周扫码**。机制见 secrets 库 zfc-10。

