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
