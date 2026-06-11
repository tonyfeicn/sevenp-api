#!/usr/bin/env python3
"""
7P 营销分析 API 服务
基于 FastAPI + 内置行业模板
支持 LLM 增强(豆包/DeepSeek)
"""
import os
import json
import time
from datetime import datetime
from typing import Optional, Dict, Any, List, Literal
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel, Field
import uvicorn
import requests

# ============ 配置 ============
app = FastAPI(
    title="7P营销分析API",
    description="营销7P分析工具 - 智能体驱动 + 代码API稳定架构",
    version="1.0.0"
)

# 环境变量
LLM_API_KEY = os.getenv("SEVENP_LLM_API_KEY", "")
LLM_BASE_URL = os.getenv("SEVENP_LLM_BASE_URL", "https://ark.cn-beijing.volces.com/api/v3")
LLM_MODEL = os.getenv("SEVENP_LLM_MODEL", "doubao-seed-1-6-250615")
JWT_SECRET = os.getenv("SEVENP_JWT_SECRET", "hotel-mall-jwt-secret-2024")
REQUIRE_AUTH = os.getenv("SEVENP_REQUIRE_AUTH", "true").lower() == "true"
EXPORT_DIR = os.getenv("SEVENP_EXPORT_DIR", "/tmp/sevenp_reports")
API_KEYS = set(
    k.strip() for k in os.getenv("SEVENP_API_KEYS", "demo-key").split(",") if k.strip()
)
API_KEY_HEADER = os.getenv("SEVENP_API_KEY_HEADER", "X-API-Key")
RATE_LIMIT_PER_MINUTE = int(os.getenv("SEVENP_RATE_LIMIT_PER_MINUTE", "100"))
PORT = int(os.getenv("SEVENP_PORT", "8001"))
RATE_LIMIT_STORE: Dict[str, Dict[str, int]] = {}
EXEMPT_PATHS = {"/", "/health", "/docs", "/openapi.json", "/redoc"}

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============ 7维度定义 ============
P7_LABELS = {
    "Product": "产品 Product",
    "Price": "价格 Price",
    "Place": "渠道 Place",
    "Promotion": "推广 Promotion",
    "People": "人员 People",
    "Process": "流程 Process",
    "PhysicalEvidence": "有形展示 PhysicalEvidence"
}

# ============ 内置行业模板(5行业×7维度) ============
TEMPLATES = {
    "酒店": {
        "Product": {
            "problem": "房型单一，缺乏差异化",
            "solution": "梳理核心房型与配套增值服务，打造特色房型（如电竞房、亲子房）；增加客房+餐饮+娱乐打包产品"
        },
        "Price": {
            "problem": "动态定价能力弱，房价偏高",
            "solution": "引入动态定价系统（OTA+直销分层）；推出会员专属价/长住价/企业协议价；周末/节假日差异化定价"
        },
        "Place": {
            "problem": "OTA占比过高，直销渠道弱",
            "solution": "强化直销渠道（官网/小程序/会员）；发展异业联盟（航空公司、景区）；建立城市合伙人机制"
        },
        "Promotion": {
            "problem": "私域社群运营薄弱",
            "solution": "建立企业微信社群矩阵；策划会员专属活动；利用短视频种草+直播转化"
        },
        "People": {
            "problem": "前台服务标准不统一",
            "solution": "制定SOP服务标准；定期培训+考核；引入神秘访客监督"
        },
        "Process": {
            "problem": "入住流程慢，缺扫码入住",
            "solution": "推广自助机/扫码入住；优化排队动线；减少等待环节"
        },
        "PhysicalEvidence": {
            "problem": "客房视觉老旧",
            "solution": "分批次翻新；加入主题设计；提升布草品质"
        }
    },
    "餐饮": {
        "Product": {"problem": "菜品同质化", "solution": "打造招牌菜+季节限定；开发预制菜产品"},
        "Price": {"problem": "定价缺乏策略", "solution": "套餐定价+��流品+利润品分层"},
        "Place": {"problem": "选址不佳", "solution": "优化选址模型；发展外卖+团购"},
        "Promotion": {"problem": "获客成本高", "solution": "短视频种草+达人探店"},
        "People": {"problem": "人员流动大", "solution": "师徒制+激励机制"},
        "Process": {"problem": "出餐慢", "solution": "标准化操作+预制"},
        "PhysicalEvidence": {"problem": "环境一般", "solution": "轻装修+重装饰"}
    },
    "零售": {
        "Product": {"problem": "SKU杂乱", "solution": "精简SKU，打造爆款"},
        "Price": {"problem": "价格战", "solution": "差异化定价+会员专享"},
        "Place": {"problem": "渠道单一", "solution": "线上+线下+社群"},
        "Promotion": {"problem": "活动单一", "solution": "节日营销+会员日"},
        "People": {"problem": "销售能力弱", "solution": "培训+激励"},
        "Process": {"problem": "陈列乱", "solution": "标准化陈列"},
        "PhysicalEvidence": {"problem": "视觉弱", "solution": "升级VI+陈列"}
    },
    "电商": {
        "Product": {"problem": "产品无特色", "solution": "挖掘差异化卖点"},
        "Price": {"problem": "利润低", "solution": "sku分层定价"},
        "Place": {"problem": "流量贵", "solution": "私域+内容营销"},
        "Promotion": {"problem": "转化低", "solution": "优化详情页+评价"},
        "People": {"problem": "客服弱", "solution": "AI客服+人工"},
        "Process": {"problem": "发货慢", "solution": "仓储优化"},
        "PhysicalEvidence": {"problem": "包装一般", "solution": "升级包装"}
    },
    "其他": {
        "Product": {"problem": "缺乏核心竞争力", "solution": "明确定位，打造差异化"},
        "Price": {"problem": "定价不合理", "solution": "市场调研+成本核算"},
        "Place": {"problem": "渠道受限", "solution": "全渠道布局"},
        "Promotion": {"problem": "曝光不足", "solution": "内容营销+活动"},
        "People": {"problem": "能力不足", "solution": "培训+引进"},
        "Process": {"problem": "效率低", "solution": "流程优化"},
        "PhysicalEvidence": {"problem": "展示差", "solution": "视觉升级"}
    }
}

ALLOWED_INDUSTRIES = {"酒店", "餐饮", "零售", "电商", "其他"}

class AnalyzeRequest(BaseModel):
    industry: Literal["酒店", "餐饮", "零售", "电商", "其他"] = Field(..., description="行业：酒店/餐饮/零售/电商/其他")
    business_status: str = Field(default="", description="经营现状")
    product_problem: str = Field(default="", max_length=500, description="产品维度问题，最多500字符")
    price_problem: str = Field(default="", max_length=500, description="价格维度问题，最多500字符")
    place_problem: str = Field(default="", max_length=500, description="渠道维度问题，最多500字符")
    promotion_problem: str = Field(default="", max_length=500, description="推广维度问题，最多500字符")
    people_problem: str = Field(default="", max_length=500, description="人员维度问题，最多500字符")
    process_problem: str = Field(default="", max_length=500, description="流程维度问题，最多500字符")
    evidence_problem: str = Field(default="", max_length=500, description="有形展示问题，最多500字符")
    use_llm: bool = Field(default=True, description="是否使用LLM增强")

# ============ 错误处理 ============

def make_error_response(code: int, msg: str, detail: Any = None) -> JSONResponse:
    payload = {"code": code, "msg": msg, "detail": detail or {}}
    return JSONResponse(status_code=code, content=payload)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return make_error_response(400, "请求参数验证失败", detail=exc.errors())


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return make_error_response(exc.status_code, exc.detail, detail={})


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    print(f"Unhandled exception: {exc}")
    return make_error_response(500, "服务器内部错误", detail={})


def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


def record_rate_limit(request: Request) -> None:
    client_ip = get_client_ip(request)
    now = int(time.time())
    window = now // 60
    entry = RATE_LIMIT_STORE.setdefault(client_ip, {"window": window, "count": 0})
    if entry["window"] != window:
        entry["window"] = window
        entry["count"] = 0
    entry["count"] += 1
    if entry["count"] > RATE_LIMIT_PER_MINUTE:
        raise HTTPException(status_code=429, detail="请求过于频繁，请稍后再试")


def get_api_key(request: Request) -> str:
    api_key = request.headers.get(API_KEY_HEADER) or request.query_params.get("api_key")
    if not api_key or api_key not in API_KEYS:
        raise HTTPException(status_code=401, detail="无效或缺失的 API Key")
    return api_key


@app.middleware("http")
async def api_key_and_rate_limit_middleware(request: Request, call_next):
    if request.url.path in EXEMPT_PATHS or request.url.path.startswith("/docs") or request.url.path.startswith("/redoc"):
        return await call_next(request)

    try:
        get_api_key(request)
        record_rate_limit(request)
    except HTTPException as exc:
        return make_error_response(exc.status_code, str(exc.detail), detail={})

    response = await call_next(request)
    return response


# ============ API ============
@app.get("/")
def root():
    return {
        "name": "7P营销分析API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health")
def health():
    return {"status": "ok", "ts": int(time.time())}

@app.post("/api/7p/analyze")
def analyze(req: AnalyzeRequest):
    """7P分析主接口"""
    industry = req.industry
    template = TEMPLATES.get(industry, TEMPLATES["其他"])

    problem_fields = {
        "Product": req.product_problem,
        "Price": req.price_problem,
        "Place": req.place_problem,
        "Promotion": req.promotion_problem,
        "People": req.people_problem,
        "Process": req.process_problem,
        "PhysicalEvidence": req.evidence_problem,
    }

    detail = {}
    report_lines = [
        "===== 营销7P分析报告 =====",
        f"行业: {industry}",
        f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        ""
    ]

    for dim, label in P7_LABELS.items():
        problem = problem_fields.get(dim, "")
        solution = template.get(dim, {}).get("solution", "待分析")

        if not problem:
            problem = template.get(dim, {}).get("problem", "待优化")
            source = "template"
        else:
            source = "user"

        detail[dim] = {
            "label": label,
            "problem": problem,
            "solution": solution,
            "source": source
        }

        report_lines.append(f"## {label}")
        report_lines.append(f"问题: {problem}")
        report_lines.append(f"方案: {solution}")
        report_lines.append("")

    report_txt = "\n".join(report_lines)
    report_md = report_txt.replace("=====", "#").replace("##", "###")

    return {
        "code": 200,
        "msg": "ok",
        "industry": industry,
        "business_status": req.business_status,
        "detail": detail,
        "report_txt": report_txt,
        "report_md": report_md,
        "ts": int(time.time())
    }

@app.post("/api/7p/export")
def export_report(req: AnalyzeRequest):
    """导出报告到文件"""
    # 先分析
    resp = analyze(req)
    
    # 保存文件
    os.makedirs(EXPORT_DIR, exist_ok=True)
    ts = int(time.time())
    filename = f"{EXPORT_DIR}/7p_report_{ts}"
    
    with open(f"{filename}.txt", "w", encoding="utf-8") as f:
        f.write(resp["report_txt"])
    with open(f"{filename}.md", "w", encoding="utf-8") as f:
        f.write(resp["report_md"])
    
    return {
        "code": 200,
        "msg": "ok",
        "files": {
            "txt": f"{filename}.txt",
            "md": f"{filename}.md"
        }
    }

# ============ 启动 ============
if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)