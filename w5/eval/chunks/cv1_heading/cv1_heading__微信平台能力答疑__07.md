## 2.4 合规注意（容易漏，导致提审被拒）

`wx.openLocation` 属于隐私接口，需要两处配置，缺一可能在审核时被卡：

1. `miniprogram/app.json` 里声明：
   ```json
   "requiredPrivateInfos": ["getLocation", "chooseLocation", "openLocation"]
   ```
2. 小程序后台（mp.weixin.qq.com）→ 设置 → 服务内容声明 → **用户隐私保护指引**里勾选「位置信息」，用途写"用于向访客展示聚餐地点并提供导航"。

本项目已在 `app.json` 中声明，第 2 项需要你在后台点一下（项目首次提审前完成即可）。

