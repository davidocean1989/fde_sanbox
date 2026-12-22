---
title: FDE-工程04-统一错误形状与健康检查分层
tags: [fde, 工程, 错误处理, 健康检查, FastAPI, 原子知识点]
updated_at: 2026-11-04
source: workbuddy
---

## 一句话
客户端永远不该猜错误长什么样；编排系统永远该能区分「进程活着」和「能干活」。

## 统一错误形状
自定义 `AppError` 基类 + 全局异常处理器，所有错误统一返回：
```json
{"error": {"code": "...", "message": "...", "detail": {}}}
```
错误必须被记录（`log.error` 带 code/msg/path/detail），否则线上永远查不到。

## 健康检查分两层
| 端点 | 语义 | 给谁用 |
|---|---|---|
| `/healthz` | liveness：进程活着就 200 | 容器探针 |
| `/readyz` | readiness：依赖可用才 200 | 负载均衡 |

混在一起会导致故障时被反复重启 —— 依赖挂了，但进程是活的，k8s 会一直重启它，越重启越糟。

## 新手最常犯的三个接口设计错误
1. 只有一个 `/health`。
2. 错误返回 `200 + {"code": -1}`。HTTP 状态码是给机器看的，业务码是给人看的，两个都要对。
3. 同步阻塞调用混进 async 函数。`requests.get()`、`time.sleep()`、本地大模型推理会把事件循环卡死 —— 要么用 `httpx.AsyncClient`，要么套 `run_in_threadpool`。

## 出处
《FDE-12周转型教程》1.5
