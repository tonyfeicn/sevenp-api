# 7P营销分析API

7P营销分析API是一个基于FastAPI的营销7P分析服务，支持行业模板分析、LLM增强、统一错误响应、API Key认证和速率限制。

## 主要功能

- 7P营销分析接口 `/api/7p/analyze`
- 报告导出接口 `/api/7p/export`
- 健康检查 `/health`
- API Key身份认证
- 每个IP 100次/分钟速率限制
- 输入校验：industry 仅允许酒店/餐饮/零售/电商/其他，问题字段最大500字符

## 运行方式

### Docker

```sh
cp .env.template .env
docker compose up -d --build
```

服务启动后访问 `http://localhost:8001`

### 本地运行

```sh
python tools/sevenp_api_server.py
```

## API 说明

### 根路径

- `GET /`

返回服务名称与版本信息。

### 健康检查

- `GET /health`

返回 `status` 和时间戳。

### 分析接口

- `POST /api/7p/analyze`

请求示例：

```json
{
  "industry": "酒店",
  "business_status": "OTA依赖严重",
  "product_problem": "房型同质化",
  "use_llm": false
}
```

### 导出接口

- `POST /api/7p/export`

返回生成的报告文件路径。

## 环境变量

- `SEVENP_API_KEYS`
- `SEVENP_API_KEY_HEADER`
- `SEVENP_LLM_API_KEY`
- `SEVENP_LLM_BASE_URL`
- `SEVENP_LLM_MODEL`
- `SEVENP_REQUIRE_AUTH`
- `SEVENP_RATE_LIMIT_PER_MINUTE`
- `SEVENP_PORT`
- `UVICORN_WORKERS`

## 文档

详细 API 参考见 `docs/api-reference.md`。
