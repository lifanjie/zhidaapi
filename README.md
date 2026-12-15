# zhidaapi SDK（仓库骨架 v0）

面向开发者与 AI Agent 的 A 股数据 API（筹备中）。本仓库是 **SDK / MCP 仓库骨架**，当前仅包含最小 Python 客户端骨架与可运行的离线示例；**生产数据 API 尚未上线**。

仓库地址：<https://github.com/lifanjie/zhidaapi>

> 状态：内测筹备。数据源授权与合规审查进行中；当前线上只有落地页、等待名单与支持工单：
> - 官网 / 免费端点示例：<https://lifanjie.cn/zhidaapi/>
> - 价格规划：<https://lifanjie.cn/zhidaapi/pricing.html>
> - 支持与 FAQ：<https://lifanjie.cn/zhidaapi/support.html>
> - vs Tushare 事实对比：<https://lifanjie.cn/zhidaapi/compare-tushare.html>
> - 加入等待名单（价格开放时优先通知）：<https://lifanjie.cn/zhidaapi/#waitlist>

## 安装

当前尚未发布到 PyPI，不能通过 `pip install` 获取。请从本仓库直接运行示例：

```bash
python examples/quickstart.py
```

或在本地将 `python/` 加入 `PYTHONPATH` 后导入：

```bash
PYTHONPATH=python python -c "from zhidaapi import ZhidaapiClient; print(ZhidaapiClient)"
```

（Windows PowerShell：`$env:PYTHONPATH="python"; python examples/quickstart.py`）

## 快速开始（示例）

```python
from zhidaapi import ZhidaapiClient, ZhidaapiError

client = ZhidaapiClient(base_url="https://your-api-base")  # 生产端点未上线，当前请先看 examples/quickstart.py 的离线样例
resp = client.quote("sh600519", limit=5)
print(resp["data"]["rows"])
```

> 示例 `examples/quickstart.py` 使用内置的**合成样例数据**（`meta.data_status = "sample"`）运行，不访问真实行情，不构成投资建议。生产端点上线时间见等待名单通知。

## 统一响应信封（契约）

成功：
```json
{
  "ok": true,
  "endpoint": "/v1/quote",
  "tier": "free",
  "elapsed_ms": 0.1,
  "source": "sample_a",
  "data": {"...": "..."},
  "meta": {"billed": false, "data_status": "sample", "disclaimer": "不构成投资建议"}
}
```

失败：`ok=false`、`data=null`，附 `error: {code, message, details}`；失败 / 限流 / 鉴权失败不计费（规划口径，以正式条款为准）。

规划中的三个免费端点（仅契约原型，尚未上线生产）：
- `GET /v1/quote?code=sh600519&limit=5`：最近 N 个交易日行情，日期降序；
- `GET /v1/kline?code=sh600519&period=day&count=5`：日/周/月 K 线，契约固定前复权（qfq）；
- `GET /v1/hot?category=stock`：热搜股票 / 文章 / 板块，三类结构分开。

## 价格规划（未开放购买）

四档月付 **¥9.9 / ¥29.9 / ¥99 / ¥199**，机构档年付 **¥1,999**；免注册试用、按量买断、失败不计费为规划特性。详见 <https://lifanjie.cn/zhidaapi/pricing.html>。当前未开放注册、购买或正式 API 调用。

## 目录结构

```
zhidaapi-sdk/
├── README.md
├── python/zhidaapi/__init__.py   # 最小 Python 客户端骨架（统一信封解析 + 错误类型）
├── examples/quickstart.py        # 可离线运行的合成样例示例
└── mcp/README.md                 # MCP server 骨架占位（尚未实现）
```

## 免责声明与边界

- 不提供荐股、收益预测、自动交易或投资建议；所有示例不构成投资建议。
- 数据源授权与合规审查进行中；未授权数据源不会进入生产；不宣称交易所 / L2 / 任何第三方授权。
- 当前没有任何真实行情数据服务；示例与输出的均为合成样例。

## 许可证

待定（正式开源发布前确认）。代码许可与数据许可是两回事：本仓库不包含、也不授予任何数据再分发许可。

## 发布状态（待办）

- [x] 已创建公开仓库：<https://github.com/lifanjie/zhidaapi>（2026-12-15）
- [ ] 推送本地骨架到 `main`（本地提交 `1f5d404` 已准备；等待 GitHub 认证授权后推送）
- [ ] 生产数据端点上线后接入真实 API 并补充安装包发布（依赖计划中的法务/授权门禁，当前任务已按用户指示跳过）
