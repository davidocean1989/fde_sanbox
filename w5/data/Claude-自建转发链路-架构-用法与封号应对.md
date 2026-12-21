---
title: Claude 自建转发链路：架构、用法与封号应对
tags: [claude, anthropic, 转发, caddy, vps, 封号, 手机端, cherry-studio]
updated_at: 2026-10-30
source: workbuddy
---

# Claude 自建转发链路（api.hululugarden.com）

结论：Anthropic API 经由自有腾讯云硅谷机反代接入，数据不经第三方，2026-10-30 全链路验收通过。定位是「限时工具」，不是生产依赖——RAG、小程序、财务报表不得挂靠此链路。

## 架构

客户端（Cherry Studio / Claude Code / 手机 ChatBox）→ https://api.hululugarden.com → 43.153.119.230（txy-rag，Caddy v2.11.7 纯反代）→ api.anthropic.com。

- Cloudflare 灰云 A 记录，TTL 300（换机只改 DNS，5 分钟生效）
- Caddyfile：header_up Host api.anthropic.com + 去掉 X-Forwarded-For/Proto/Host 三标头
- 与 RAG 零冲突：RAG 走 cloudflared 出站隧道，不占本机 80/443
- 配置快照：dotcfg-snapshot/claude-relay/

## IP 健康判据

POST /v1/messages 无 key：401 = 干净；403 = 被封；超时 = 不通。GET 返回 405 属正常。北京家宽裸连实测 403。

## 账号与计费

Console 账号（Google 登录，Guowei Dai），$5 credit，auto-reload 关闭。key relay-main（2027-10-31 到期，存 secrets）。模型 ID：claude-haiku-5-5 / claude-sonnet-5-5 / claude-opus-5-5 / claude-fable-5-1。Sonnet 5.5 $2/$10 每百万 token。5.5 自适应思考默认开启，max_tokens 太小会被 thinking 吃掉。

## 客户端用法

- Cherry Studio（Mac）：自定义服务商，Anthropic Base URL 填 https://api.hululugarden.com（OpenAI 栏留空），模型手动添加
- Claude Code（v2.1.314，~/.local/bin/claude）：cd 进项目目录 → claude-on → claude；自动设 ANTHROPIC_MODEL=claude-sonnet-5-5 / SMALL_FAST_MODEL=claude-haiku-5-5；claude-status 查链路。不要在家目录直启（会要求信任整个家目录）
- 手机：ChatBox，提供方选 Anthropic 协议，同一 Base URL + key，不需挂代理
- 省钱：一会话一事，完事 /clear；平时别挂 Opus

## Cherry Studio 坑位

预装「产品反馈」「Cherry 小助手」带系统提示词，会拒掉写文案/图片点评等非本职请求——先新建空白智能体。Claude Code 主题分两层：/theme 管文字配色，窗口底色由 Terminal.app 描述文件决定（选 Pro/Homebrew），推荐终端 Pro + Dark mode/Auto。贴图用 Ctrl+V 或拖文件进窗口。

## 多模态实测

2026-10-30 经链路发 7 张图给 Sonnet 5.5，图像正常识别并据此作答，证明图像输入无阻碍。单轮图文约 6.2 万 token（大头是图）。Claude 只读图不生成图，出图走 ImageGen。

## 使用纪律（观察期）

头 1-2 周低频、白天用夜里停、不跑批处理；单账号不建备用号；同卡不挂多账号。被封：换新机 → 拷 Caddyfile → 改 DNS → 验证，≈$5 / 30 分钟。观察 1-2 周后可迁 RackNerd $21.99/年 隔离。

## 背景要点

Anthropic 支持地区不含中国大陆/港澳；封号三层：政策 + 技术画像 + 处置（申诉驳回率约九成）。蒸馏 = 批量采 API 输出训练竞品，是重点打击对象。Dario Amodei 无华裔血统，2014-15 曾任职百度，对华强硬源于安全主义 + 商业护城河同向。
