## 落地
`FastMCP("name")` + `@mcp.tool()` 装饰器，参数用 `Field(description=...)` 写清约束（`ge=1, le=20`）；本地集成用 `mcp.run(transport="stdio")`，对外服务用 `streamable-http`。

