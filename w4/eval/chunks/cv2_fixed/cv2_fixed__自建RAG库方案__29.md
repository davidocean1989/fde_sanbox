PY

# 2. 用小分片重新入库
docker compose run --rm -T -e CHUNK_CHARS=320 -v /srv/rag:/app --entrypoint python mcp \
  index_docs.py --input /app/corpus/secrets --namespace secrets
```

漏掉第 1 步，新旧片段会并存，检索时旧的那批照样被召回。

### 修订：令牌按"平台"发，不按"设备"发（2026-09-19 三次调整）

一开始给 WorkBuddy 发了两条令牌（Mac mini 一条、MacBook 一条），理由是「连接器配置是本机文件，两台各一份」。用户质疑：连接器不是跟着 WorkBuddy 这个软件的吗？一个平台一条就够了。

**这个质疑是对的，我把"设备"和"平台"混为一谈了。**

事实层面（实证过）：

```
~/.workbuddy/mcp.json        本机真实文件，不是软链接
setup-macbook.sh 的同步清单：
  DOT_DIRS="memory skills"
  DOT_FILES="MEMORY.md SOUL.md IDENTITY.md USER.md BOOTSTRAP.md settings.json"
  ↑ 没有 mcp.json
```

连接器配置确实不跟账号走、也不走 iCloud（刻意排除，因为内含本机 connector 端口，同步过去会指向不存在的服务）。两台 Mac 确实要各填一次。

但**"要填两次"不等于"要两条令牌"**。WorkBuddy 只是一个平台，两个配置文件填同一个值即可。设备级隔离的收益也站不住：真丢一台 Mac，那机器上还有 SSH 密钥、浏览器登录态这些更严重的东西，单独吊销一个只读检索令牌没多大意义，反而多一处维护。

最终：**三条令牌 —— ChatGPT / 豆包 / WorkBuddy**。MacBook 那台手动填 WorkBuddy 那条同样的值。

（已废弃的两条：通用令牌 86607b72、MacBook 令牌 77436de7，实测均返回 401。）

顺带修掉一个分片问题：单条令牌的 md 如果超过 CHUNK_CHARS，会被切成两片，值在第一片，而问「MacBook 要填什么」偏偏命中第二片——召回了片段却拿不到值。把这类文件压到 320 字以内，保证一片装下。

### ChatGPT 接入：路径内嵌令牌（2026-09-19 晚）

实测 ChatGPT 自定义连接器的身份验证下拉**只有 OAuth / 无身份验证 / 混合**，没有自定义 header 入口（此前查到的"支持 Custom header"说法不适用于当前版本）。

业界通行解法：**令牌嵌 URL 路径**。AuthMiddleware 扩展为三种凭据任选其一：
