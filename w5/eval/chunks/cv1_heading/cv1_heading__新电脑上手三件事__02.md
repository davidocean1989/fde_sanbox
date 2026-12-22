## 第二步：授权飞书（每台机器一次，之后不用再扫）

```bash
LARK=~/.workbuddy/binaries/node/cli-connector-packages/bin/lark-cli
$LARK auth login --domain base        # 出二维码，手机扫，页面上点"授权"
$LARK auth status --json              # user 显示 ready / valid 即可
```

每台机器各自授权，不要复制令牌文件（refresh token 刷新后旧的失效，会互相踢掉）。

