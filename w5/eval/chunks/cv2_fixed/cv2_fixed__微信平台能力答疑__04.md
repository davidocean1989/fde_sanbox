`wx.openLocation` 属于隐私接口，需要两处配置，缺一可能在审核时被卡：

1. `miniprogram/app.json` 里声明：
   ```json
   "requiredPrivateInfos": ["getLocation", "chooseLocation", "openLocation"]
   ```
2. 小程序后台（mp.weixin.qq.com）→ 设置 → 服务内容声明 → **用户隐私保护指引**里勾选「位置信息」，用途写"用于向访客展示聚餐地点并提供导航"。

本项目已在 `app.json` 中声明，第 2 项需要你在后台点一下（项目首次提审前完成即可）。

## 2.5 V2 可选增强（等有备案域名再做）

如果以后你想做到"点一下直接唤起高德"，方案是：

1. 准备一个已备案域名，放一个 `nav.html`
2. 小程序内建 `pages/nav/nav` 页面，里面放 `<web-view src="https://你的域名/nav.html?lat=&lng=&name=">`
3. `nav.html` 里检测 UA，自动跳对应 Scheme：

   ```
   高德：iosamap://path?sourceApplication=xxx&dname={名称}&dlat={纬度}&dlon={经度}&dev=0&t=0
   百度：baidumap://map/direction?destination=latlng:{纬度},{经度}|name:{名称}&mode=driving&src=xxx
   腾讯：qqmap://map/routeplan?type=drive&to={名称}&tocoord={纬度},{经度}&referer=xxx
   ```
4. Scheme 唤起失败时（没装该 App）自动降级到 `wx.openLocation`

**评估**：收益是省一次点击，成本是备案域名 + 一个 H5 页面 + 审核风险。
建议先把 V1 上线用起来，真的觉得那次点击碍事再补。

---

# 附：一句话总结

- **头像昵称**：没人填也完全能用，识别靠链接不靠头像；群里那些小程序能显示，是因为每个人都在里面手动授权过。
- **导航**：现在点「一键导航」→ 微信地图 → 右下角「导航」→ 高德/百度/Apple 随便选，只多一次点击，零风险；想做到一键直达需要备案域名，留到 V2。

