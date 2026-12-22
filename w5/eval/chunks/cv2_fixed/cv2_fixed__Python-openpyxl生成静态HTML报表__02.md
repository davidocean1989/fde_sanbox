  <table>
    {"".join(f"<tr><td>{r['date']}</td><td>{r['amount']}</td></tr>" for r in rows)}
  </table>
</body></html>'''

with open('output.html', 'w', encoding='utf-8') as f:
    f.write(html)
```

**数字格式化：**

```python
def fmt(n):
    return f"¥{n:,.2f}"
```

**日期处理要点：**
- openpyxl 读取的日期可能是 datetime 对象，也可能是字符串，需用 `hasattr(val, 'strftime')` 判断
- 写入时确保设置单元格格式：`cell.number_format = 'YYYY-MM-DD'`

**HTML 设计要点：**
- 全部 CSS 内联，单文件可直接打开
- 使用 CSS Grid 做响应式布局，移动端单列展示
- 金额使用 `font-variant-numeric: tabular-nums` 保证对齐

## 适用边界
- 适合数据量较小（百行级别）的简单报表，大数据量应考虑专业报表工具
- 动态交互（筛选、排序、搜索）需要额外加 JS，复杂度上升
- 未验证：Excel 中的公式单元格读取后是计算值还是公式字符串（需确认 data_only 参数）
- 未验证：含合并单元格、图表、宏的 Excel 能否正常读取
