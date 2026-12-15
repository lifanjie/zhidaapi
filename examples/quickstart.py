#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""zhidaapi SDK 骨架示例（可在本地直接运行）。

当前生产数据端点尚未上线，本示例使用内置合成样例传输（meta.data_status=sample），
仅演示统一响应信封、字段读取与错误处理，不构成投资建议。
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))

from zhidaapi import ZhidaapiClient, ZhidaapiError  # noqa: E402

DISCLAIMER = "合成样例数据，仅演示字段结构，不构成投资建议"


def sample_transport(path, params):
    if path == "/v1/quote":
        if params.get("code") != "sh600519":
            return {
                "ok": False, "endpoint": path, "tier": "free", "elapsed_ms": 0.1, "source": "none", "data": None,
                "error": {"code": "INVALID_PARAM", "message": "示例仅支持 sh600519", "details": {}},
                "meta": {"billed": False, "data_status": "sample", "disclaimer": DISCLAIMER},
            }
        return {
            "ok": True, "endpoint": path, "tier": "free", "elapsed_ms": 0.1, "source": "sample_a",
            "data": {
                "code": "sh600519", "count": 1,
                "units": {"price": "元", "volume": "手", "amount": "元", "turnover": "%"},
                "rows": [{"date": "2026-12-15", "open": 145.21, "high": 146.66, "low": 144.34,
                          "close": 145.79, "volume": 14193, "amount": 206919747.0, "turnover": 1.6}],
            },
            "meta": {"cache": "miss", "billed": False, "data_status": "sample", "disclaimer": DISCLAIMER},
        }
    if path == "/v1/kline":
        return {
            "ok": True, "endpoint": path, "tier": "free", "elapsed_ms": 0.1, "source": "sample_a",
            "data": {"code": "sh600519", "period": params.get("period", "day"), "adj": "qfq", "count": 0,
                     "fields": ["date", "open", "high", "low", "close", "volume", "amount"], "rows": []},
            "meta": {"billed": False, "data_status": "sample", "disclaimer": DISCLAIMER},
        }
    if path == "/v1/hot":
        return {
            "ok": True, "endpoint": path, "tier": "free", "elapsed_ms": 0.1, "source": "sample_a",
            "data": {"category": params.get("category", "stock"), "count": 1,
                     "rows": [{"rank": 1, "code": "sh600000", "name": "示例股份A", "heat": 98200, "change_pct": 1.25}]},
            "meta": {"billed": False, "data_status": "sample", "disclaimer": DISCLAIMER},
        }
    return {"ok": False, "endpoint": path, "tier": "free", "elapsed_ms": 0.0, "source": "none", "data": None,
            "error": {"code": "ENDPOINT_NOT_FOUND", "message": "未知端点", "details": {}},
            "meta": {"billed": False, "data_status": "sample", "disclaimer": DISCLAIMER}}


def main():
    client = ZhidaapiClient(transport=sample_transport)
    quote = client.quote("sh600519", limit=1)
    print("quote:", json.dumps(quote["data"]["rows"][0], ensure_ascii=False))
    hot = client.hot("stock")
    print("hot:", json.dumps(hot["data"]["rows"][0], ensure_ascii=False))
    try:
        client.quote("invalid")
    except ZhidaapiError as exc:
        print("error:", exc.code, "-", exc.message)
    print("NOTE:", DISCLAIMER)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
