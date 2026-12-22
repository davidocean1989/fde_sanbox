---
title: Excel收支汇总表行号错位Bug排查与防范
tags: [Excel, 排错, 财务, 数据质量]
updated_at: 2026-10-05
---

# Excel 收支汇总表行号错位 Bug 排查与防范

## 一句话检索句
为什么 Excel 汇总表数据对不上？行号错位导致改错行的问题怎么避免？

## 结论
当收支汇总表存在多行分类（含空行、"其他"行等）时，用硬编码行号（如 `ws['B8']`）修改"合计"行极易改错。正确做法是按行内容的"类别"名称匹配定位，而非固定行号。

## 依据与数据
**实际踩坑案例：**
- 预期：修改第 8 行"合计"行的收入和余额
- 实际：第 8 行是"其他"行，第 9 行才是"合计"行
- 结果：新收入被加到"其他"分类，"合计"数字一直停留在旧值，网站显示的总收入/总余额比实际少

**错误代码（按行号硬编码）：**

```python
ws_summary['B8'] = new_total_income   # 实际改到了"其他"行
ws_summary['D8'] = new_balance
```

**正确代码（按类别名称匹配）：**

```python
for row in ws_summary.iter_rows(min_row=2, max_row=ws_summary.max_row):
    if row[0].value == '合计':
        row[1].value = new_total_income   # B列-收入
        row[3].value = new_balance        # D列-余额
        break
```

**验证方法：**
- 修改后打印全部汇总行，人工核对类别名和值是否对应
- 对比修改前后的总收入、总支出、余额是否符合预期
