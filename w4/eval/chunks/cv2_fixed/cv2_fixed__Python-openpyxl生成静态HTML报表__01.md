---
title: Python+openpyxl读取Excel生成静态HTML报表
tags: [Python, Excel, HTML, 报表, openpyxl]
updated_at: 2026-10-05
---

# Python + openpyxl 读取 Excel 生成静态 HTML 报表

## 一句话检索句
如何用 Python 的 openpyxl 读取 Excel 数据并生成可部署的静态 HTML 报表？

## 结论
使用 openpyxl 读取 Excel 的各 sheet 数据，在 Python 中组装为列表字典结构，用 f-string 拼接完整 HTML 字符串（含内联 CSS），输出为单文件 HTML 后部署到静态托管平台。核心优势是数据单一来源、无前端依赖、可完全自动化。

## 依据与数据
**核心依赖：** openpyxl（Python 库，无需额外前端构建工具）

**基本流程：**

```python
import openpyxl

wb = openpyxl.load_workbook('报表.xlsx')

# 读取数据
ws = wb['收入明细']
rows = []
for row in ws.iter_rows(min_row=2, values_only=True):
    rows.append({
        'date': row[0].strftime('%Y-%m-%d') if hasattr(row[0], 'strftime') else str(row[0]),
        'amount': float(row[3]),
        'remark': row[4] or ''
    })

# 排序
rows.sort(key=lambda x: x['date'], reverse=True)

# 生成HTML（用f-string拼接，CSS全部内联）
html = f'''<!DOCTYPE html>
<html><head>...内联CSS...</head><body>
