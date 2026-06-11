# 7P营销分析API 参考文档

## 根路径

- `GET /`
- 返回服务名称、版本、文档和健康检查地址。

```json
{
  "name": "7P营销分析API",
  "version": "1.0.0",
  "docs": "/docs",
  "health": "/health"
}
```

## 健康检查

- `GET /health`
- 返回健康状态和时间戳。

```json
{
  "status": "ok",
  "ts": 1690000000
}
```

## 7P 分析接口

- `POST /api/7p/analyze`
- 请求头必须包含 `X-API-Key`
- 支持 JSON body

请求体字段：

- `industry`：酒店/餐饮/零售/电商/其他
- `business_status`：经营现状，可选
- `product_problem`：产品问题，最多500字符
- `price_problem`：价格问题，最多500字符
- `place_problem`：渠道问题，最多500字符
- `promotion_problem`：推广问题，最多500字符
- `people_problem`：人员问题，最多500字符
- `process_problem`：流程问题，最多500字符
- `evidence_problem`：有形展示问题，最多500字符
- `use_llm`：是否使用LLM增强

成功响应示例：

```json
{
  "code": 200,
  "msg": "ok",
  "industry": "酒店",
  "business_status": "OTA依赖严重",
  "detail": { ... },
  "report_txt": "...",
  "report_md": "...",
  "ts": 1690000000
}
```

## 导出报告

- `POST /api/7p/export`
- 请求头同样需包含 `X-API-Key`
- 请求体同 `analyze` 接口

成功响应示例：

```json
{
  "code": 200,
  "msg": "ok",
  "files": {
    "txt": "/tmp/sevenp_reports/7p_report_1690000000.txt",
    "md": "/tmp/sevenp_reports/7p_report_1690000000.md"
  }
}
```

## 错误响应

错误统一返回：

```json
{
  "code": 400,
  "msg": "错误描述",
  "detail": {...}
}
```

常见错误：

- `401`：无效或缺失 API Key
- `429`：请求过于频繁
- `400`：参数校验失败
- `500`：服务器内部错误
