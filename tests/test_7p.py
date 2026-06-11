"""
7P营销API测试
"""
import pytest

AUTH_HEADERS = {"X-API-Key": "demo-key"}

class Test7PAPI:
    """7P API测试套件"""

    def test_root(self, client):
        """测试根路径"""
        r = client.get("/")
        assert r.status_code == 200
        data = r.json()
        assert data["name"] == "7P营销分析API"
        assert data["version"] == "1.0.0"

    def test_health(self, client):
        """测试健康检查"""
        r = client.get("/health")
        assert r.status_code == 200
        data = r.json()
        assert data["status"] == "ok"
        assert "ts" in data

    def test_auth_missing_key(self, client):
        payload = {"industry": "酒店", "use_llm": False}
        r = client.post("/api/7p/analyze", json=payload)
        assert r.status_code == 401
        data = r.json()
        assert data["code"] == 401
        assert "API Key" in data["msg"]

    def test_auth_invalid_key(self, client):
        payload = {"industry": "酒店", "use_llm": False}
        r = client.post("/api/7p/analyze", json=payload, headers={"X-API-Key": "bad-key"})
        assert r.status_code == 401
        data = r.json()
        assert data["code"] == 401
        assert "API Key" in data["msg"]

    def test_analyze_hotel(self, client):
        """测试酒店行业分析"""
        payload = {
            "industry": "酒店",
            "business_status": "OTA依赖严重",
            "product_problem": "房型同质化",
            "use_llm": False
        }
        r = client.post("/api/7p/analyze", json=payload, headers=AUTH_HEADERS)
        assert r.status_code == 200
        data = r.json()
        assert data["code"] == 200
        assert data["industry"] == "酒店"  # 应识别为酒店行业
        assert "detail" in data
        assert len(data["detail"]) == 7  # 7个维度

    def test_analyze_restaurant(self, client):
        """测试餐饮行业分析"""
        payload = {
            "industry": "餐饮",
            "use_llm": False
        }
        r = client.post("/api/7p/analyze", json=payload, headers=AUTH_HEADERS)
        assert r.status_code == 200
        data = r.json()
        assert data["industry"] == "餐饮"

    def test_analyze_retail(self, client):
        """测试零售行业分析"""
        payload = {
            "industry": "零售",
            "use_llm": False
        }
        r = client.post("/api/7p/analyze", json=payload, headers=AUTH_HEADERS)
        assert r.status_code == 200
        data = r.json()
        assert data["industry"] == "零售"

    def test_analyze_ecommerce(self, client):
        """测试电商行业分析"""
        payload = {
            "industry": "电商",
            "use_llm": False
        }
        r = client.post("/api/7p/analyze", json=payload, headers=AUTH_HEADERS)
        assert r.status_code == 200
        data = r.json()
        assert data["industry"] == "电商"

    def test_analyze_custom_problems(self, client):
        """测试自定义问题"""
        payload = {
            "industry": "酒店",
            "product_problem": "我的产品问题",
            "price_problem": "我的价格问题",
            "use_llm": False
        }
        r = client.post("/api/7p/analyze", json=payload, headers=AUTH_HEADERS)
        assert r.status_code == 200
        data = r.json()
        # 用户输入的问题应被使用
        assert data["detail"]["Product"]["problem"] == "我的产品问题"
        assert data["detail"]["Price"]["problem"] == "我的价格问题"

    def test_analyze_invalid_industry(self, client):
        payload = {"industry": "金融", "use_llm": False}
        r = client.post("/api/7p/analyze", json=payload, headers=AUTH_HEADERS)
        assert r.status_code == 400
        data = r.json()
        assert data["code"] == 400
        assert "验证失败" in data["msg"]

    def test_analyze_problem_too_long(self, client):
        payload = {
            "industry": "酒店",
            "product_problem": "x" * 501,
            "use_llm": False
        }
        r = client.post("/api/7p/analyze", json=payload, headers=AUTH_HEADERS)
        assert r.status_code == 400
        data = r.json()
        assert data["code"] == 400
        assert "验证失败" in data["msg"]

    def test_all_7_dimensions(self, client):
        """测试7个维度完整性"""
        payload = {"industry": "酒店", "use_llm": False}
        r = client.post("/api/7p/analyze", json=payload, headers=AUTH_HEADERS)
        data = r.json()
        detail = data["detail"]
        expected_dims = ["Product", "Price", "Place", "Promotion", "People", "Process", "PhysicalEvidence"]
        for dim in expected_dims:
            assert dim in detail
            assert "problem" in detail[dim]
            assert "solution" in detail[dim]

    def test_report_generation(self, client):
        """测试报告生成"""
        payload = {"industry": "酒店", "use_llm": False}
        r = client.post("/api/7p/analyze", json=payload, headers=AUTH_HEADERS)
        data = r.json()
        assert "report_txt" in data
        assert "report_md" in data
        assert "7P" in data["report_txt"]
        assert "酒店" in data["report_txt"]

    def test_export(self, client):
        """测试导出接口"""
        payload = {
            "industry": "酒店",
            "use_llm": False
        }
        r = client.post("/api/7p/export", json=payload, headers=AUTH_HEADERS)
        assert r.status_code == 200
        data = r.json()
        assert data["code"] == 200
        assert "files" in data

    def test_rate_limit_exceeded(self, client):
        """测试频率限制"""
        payload = {"industry": "酒店", "use_llm": False}
        hit_429 = False
        for _ in range(120):
            r = client.post("/api/7p/analyze", json=payload, headers=AUTH_HEADERS)
            if r.status_code == 429:
                hit_429 = True
                data = r.json()
                assert data["code"] == 429
                assert "频繁" in data["msg"]
                break
            assert r.status_code == 200
        assert hit_429, "Expected rate limit to be exceeded after repeated requests"
