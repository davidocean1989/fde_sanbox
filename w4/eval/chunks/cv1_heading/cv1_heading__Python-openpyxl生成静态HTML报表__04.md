```

**日期处理要点：**
- openpyxl 读取的日期可能是 datetime 对象，也可能是字符串，需用 `hasattr(val, 'strftime')` 判断
- 写入时确保设置单元格格式：`cell.number_format = 'YYYY-MM-DD'`

**HTML 设计要点：**
- 全部 CSS 内联，单文件可直接打开
- 使用 CSS Grid 做响应式布局，移动端单列展示
- 金额使用 `font-variant-numeric: tabular-nums` 保证对齐

