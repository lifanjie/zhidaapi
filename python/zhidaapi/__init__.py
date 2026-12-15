# -*- coding: utf-8 -*-
"""zhidaapi Python SDK 骨架（v0，筹备期，仅结构示意）。

说明：
- 生产 API 尚未上线（数据源授权与合规审查中，见项目计划），本包仅提供客户端骨架与统一信封解析；
- 默认 HTTP 传输调用 ``ZHIDAAPI_BASE_URL`` 指向的服务；当前部署的站点只包含落地页与支持/等待名单接口，
  尚未提供 /v1 数据端点。示例 ``examples/quickstart.py`` 使用内置合成样例传输（data_status=sample）。
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable, Dict, Optional

__version__ = "0.0.1"
DISCLAIMER = "示例数据为合成样例，不构成投资建议"

Transport = Callable[[str, Dict[str, Any]], Dict[str, Any]]


class ZhidaapiError(Exception):
    """统一错误类型：携带错误码、说明与原始响应信封。"""

    def __init__(self, code: str, message: str, details: Optional[Dict[str, Any]] = None,
                 payload: Optional[Dict[str, Any]] = None):
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message
        self.details = details or {}
        self.payload = payload or {}


class ZhidaapiClient:
    """zhidaapi 客户端骨架。

    Args:
        base_url: API 基础地址（如 ``https://api.example.com``）；也可以通过环境变量
            ``ZHIDAAPI_BASE_URL`` 提供。生产端点未上线时可不传并注入 ``transport``。
        transport: 可选自定义传输函数 ``(path, params) -> response_envelope``，便于测试/离线示例。
        timeout: HTTP 超时秒数。
    """

    def __init__(self, base_url: Optional[str] = None, transport: Optional[Transport] = None,
                 timeout: int = 15):
        self.base_url = (base_url if base_url is not None else os.environ.get("ZHIDAAPI_BASE_URL", "")).rstrip("/")
        self.transport = transport
        self.timeout = timeout

    def _http_get(self, path: str, params: Dict[str, Any]) -> Dict[str, Any]:
        if not self.base_url:
            raise ZhidaapiError("NOT_CONFIGURED", "尚未配置 ZHIDAAPI_BASE_URL（生产数据端点尚未上线）")
        query = urllib.parse.urlencode(params)
        url = f"{self.base_url}{path}" + (f"?{query}" if query else "")
        req = urllib.request.Request(url, headers={"Accept": "application/json",
                                                    "User-Agent": f"zhidaapi-python/{__version__}"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                body = resp.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
        except Exception as exc:  # noqa: BLE001
            raise ZhidaapiError("TRANSPORT_ERROR", str(exc)) from exc
        try:
            return json.loads(body)
        except json.JSONDecodeError as exc:
            raise ZhidaapiError("INVALID_RESPONSE", "响应不是合法 JSON", payload={"raw": body[:300]}) from exc

    def _call(self, path: str, params: Dict[str, Any]) -> Dict[str, Any]:
        transport = self.transport or self._http_get
        payload = transport(path, params)
        if not isinstance(payload, dict):
            raise ZhidaapiError("INVALID_RESPONSE", "响应必须是 JSON 对象")
        if payload.get("ok") is not True:
            err = payload.get("error") if isinstance(payload.get("error"), dict) else {}
            raise ZhidaapiError(str(err.get("code", "UNKNOWN")), str(err.get("message", "请求失败")),
                                err.get("details"), payload)
        for key in ("ok", "endpoint", "tier", "elapsed_ms", "source", "data"):
            if key not in payload:
                raise ZhidaapiError("INVALID_RESPONSE", f"响应缺少统一信封字段：{key}", payload=payload)
        return payload

    def quote(self, code: str, limit: int = 30) -> Dict[str, Any]:
        """GET /v1/quote：最近 N 个交易日行情（原型契约）。"""
        return self._call("/v1/quote", {"code": code, "limit": limit})

    def kline(self, code: str, period: str = "day", count: int = 30) -> Dict[str, Any]:
        """GET /v1/kline：日/周/月 K 线（固定前复权 qfq 契约）。"""
        return self._call("/v1/kline", {"code": code, "period": period, "count": count})

    def hot(self, category: str = "stock") -> Dict[str, Any]:
        """GET /v1/hot：热搜股票/文章/板块（三类结构分开）。"""
        return self._call("/v1/hot", {"category": category})
