# StarFlow API 认证机制

## 概述

StarFlow API 使用 **双令牌 HMAC 签名认证**，不支持简单的 Bearer Token 或 API Key 认证方式。所有 API 请求必须携带签名信息，否则会被拒绝。

## 认证参数

每个 API 请求必须在 HTTP Header 中包含以下三个字段：

| Header 名称 | 说明 |
|-------------|------|
| `X-SF-AppKey` | 应用标识，在 StarFlow 控制台创建应用后获取 |
| `X-SF-Timestamp` | 请求时间戳（Unix 毫秒），服务端允许 ±5 分钟误差 |
| `X-SF-Signature` | HMAC-SHA256 签名值 |

## 签名计算方法

签名字符串的拼接规则如下：

```
sign_string = AppKey + "\n" + Timestamp + "\n" + RequestBody
```

使用 AppSecret 对签名字符串进行 HMAC-SHA256 计算：

```python
import hmac
import hashlib

signature = hmac.new(
    app_secret.encode('utf-8'),
    sign_string.encode('utf-8'),
    hashlib.sha256
).hexdigest()
```

## 完整认证示例

```python
import time
import hmac
import hashlib
import json
import requests

app_key = "your_app_key"
app_secret = "your_app_secret"
timestamp = str(int(time.time() * 1000))
body = json.dumps({"workflow_name": "test"})

sign_string = f"{app_key}\n{timestamp}\n{body}"
signature = hmac.new(
    app_secret.encode('utf-8'),
    sign_string.encode('utf-8'),
    hashlib.sha256
).hexdigest()

headers = {
    "Content-Type": "application/json",
    "X-SF-AppKey": app_key,
    "X-SF-Timestamp": timestamp,
    "X-SF-Signature": signature,
}

response = requests.post(
    "https://api.starflow.dev/rpc/workflow.create",
    headers=headers,
    data=body,
)
```

## 重要说明

- AppSecret **绝对不能**出现在请求中，仅用于本地签名计算
- 时间戳误差超过 5 分钟的请求会被拒绝，返回 `SF-1003` 错误
- 每个应用最多可生成 3 对 AppKey/AppSecret
- 签名区分大小写，必须使用小写十六进制字符串
- 如果请求没有 Body（如某些查询请求），则 RequestBody 部分使用空字符串
