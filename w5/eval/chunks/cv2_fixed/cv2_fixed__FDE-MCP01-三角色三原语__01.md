---
title: FDE-MCP01-三角色三原语
tags: [fde, MCP, FastMCP, 协议, 原子知识点]
updated_at: 2026-11-04
source: workbuddy
---

## 一句话
MCP 解决的是一个很实际的问题：你给 A 客户写的工具，怎么让 B 客户的 Claude / ChatGPT / 内部平台也能用？没有 MCP 之前，答案是「重写一遍」。

## 三个角色
| 角色 | 是什么 | 举例 |
|---|---|---|
| Host | 面向用户的宿主应用，持有模型 | Claude Desktop、ChatGPT、自研 Agent 平台 |
| Client | Host 内部维护的连接器，一个 server 一个 client | Host 里的 MCP 连接管理模块 |
| Server | 你写的那个暴露能力的东西 | 你的知识库检索服务 |

## 三种能力原语（别混）
| 原语 | 由谁控制 | 用途 |
|---|---|---|
| Tools | **模型**决定调用 | 有副作用的动作、需要参数的查询 |
| Resources | **应用**决定加载 | 只读数据，像文件一样被引用 |
| Prompts | **用户**主动选择 | 预置的提示模板，比如「生成周报」 |

## 落地
`FastMCP("name")` + `@mcp.tool()` 装饰器，参数用 `Field(description=...)` 写清约束（`ge=1, le=20`）；本地集成用 `mcp.run(transport="stdio")`，对外服务用 `streamable-http`。

## 你的存量优势
`rag.hululugen.com/mcp` 就是一个跑在公网、带 Bearer 鉴权、被多个客户端接入过的 MCP server。整理好写进作品集，直接覆盖 Anthropic FDE JD 里「deliver MCP servers, sub-agents, and agent skills」这一条 —— 大部分候选人这一条是空的。

## 出处
《FDE-12周转型教程》4.3；《FDE-12周逐日执行手册-融合版》W6
