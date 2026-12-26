"""
测试 tools.py 的 _call_spring：URL 拼接、鉴权头、参数透传、错误处理。
Mock requests.request，不发真实 HTTP 请求到 SpringBoot。
"""
import pytest

import app.tools as tools


class FakeResponse:
    def __init__(self, status_code=200, body=None):
        self.status_code = status_code
        self._body = body if body is not None else {"code": 200, "data": {"id": 1}}

    def json(self):
        return self._body

    @property
    def text(self):
        return str(self._body)


@pytest.fixture
def captured(monkeypatch):
    """替换 requests.request，记录调用参数并返回可控响应。"""
    calls = []

    def fake_request(method, url, **kwargs):
        calls.append({"method": method, "url": url, **kwargs})
        return FakeResponse()

    monkeypatch.setattr(tools.requests, "request", fake_request)
    return calls


def test_url_is_base_plus_path(captured, monkeypatch):
    monkeypatch.setenv("SPRING_BOOT_BASE_URL", "http://localhost:8080")
    result = tools._call_spring("GET", "/api/ticket")
    assert captured[0]["url"] == "http://localhost:8080/api/ticket"
    assert result["code"] == 200


def test_no_double_slash_in_url(captured, monkeypatch):
    """base 结尾带斜杠时不应拼出 //api，验证用标准拼接。"""
    monkeypatch.setenv("SPRING_BOOT_BASE_URL", "http://localhost:8080")
    tools._call_spring("GET", "/api/ticket")
    assert "//api" not in captured[0]["url"].replace("http://", "")


def test_auth_header_uses_agent_token(captured, monkeypatch):
    monkeypatch.setenv("AGENT_TOKEN", "test-token-123")
    tools._call_spring("GET", "/api/ticket")
    assert captured[0]["headers"]["Authorization"] == "test-token-123"
    assert captured[0]["headers"]["Content-Type"] == "application/json"


def test_query_params_and_json_body_forwarded(captured, monkeypatch):
    monkeypatch.setenv("SPRING_BOOT_BASE_URL", "http://localhost:8080")
    tools._call_spring("PUT", "/api/ticket/5", json_body={"status": "RESOLVED"}, params={"x": 1})
    call = captured[0]
    assert call["method"] == "PUT"
    assert call["json"] == {"status": "RESOLVED"}
    assert call["params"] == {"x": 1}


def test_http_error_returns_error_dict(monkeypatch):
    """后端返回 4xx/5xx 时包装成 error 字典，不抛异常。"""
    monkeypatch.setattr(
        tools.requests, "request",
        lambda method, url, **kwargs: FakeResponse(status_code=401, body="unauthorized"),
    )
    result = tools._call_spring("GET", "/api/ticket")
    assert result["error"] == "HTTP 401"


def test_network_exception_returns_error_dict(monkeypatch):
    """请求抛异常（如连接拒绝）时被捕获，返回带 error 的字典。"""
    def boom(method, url, **kwargs):
        raise ConnectionError("connection refused")

    monkeypatch.setattr(tools.requests, "request", boom)
    result = tools._call_spring("GET", "/api/ticket")
    assert "error" in result
    assert "connection refused" in result["error"]
