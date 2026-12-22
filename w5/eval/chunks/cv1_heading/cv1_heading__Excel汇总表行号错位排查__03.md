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
- 部署后立即查看网站首页的三个统计卡片

