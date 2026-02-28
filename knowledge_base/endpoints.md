# StarFlow API 端点

## 概述

StarFlow API 采用 **RPC 风格**端点设计，不使用 RESTful 风格。所有请求均使用 `POST` 方法，不使用 GET、PUT、DELETE 等 HTTP 方法。

## 基础 URL

```
https://api.starflow.dev/rpc/
```

## 端点列表

### 工作流管理

| 端点 | 说明 |
|------|------|
| `/rpc/workflow.create` | 创建新工作流 |
| `/rpc/workflow.get` | 获取工作流详情 |
| `/rpc/workflow.list` | 列出工作流 |
| `/rpc/workflow.update` | 更新工作流配置 |
| `/rpc/workflow.delete` | 删除工作流 |
| `/rpc/workflow.execute` | 触发工作流执行 |

### 任务管理

| 端点 | 说明 |
|------|------|
| `/rpc/task.create` | 在工作流中创建任务节点 |
| `/rpc/task.assign` | 分配任务给执行者 |
| `/rpc/task.complete` | 标记任务完成 |
| `/rpc/task.list` | 列出任务 |

## 请求格式

所有请求使用 JSON Body，Content-Type 必须为 `application/json`。

创建工作流示例：

```json
{
  "workflow_name": "数据处理流水线",
  "description": "每日ETL任务",
  "trigger_type": "cron",
  "trigger_config": {
    "cron_expr": "0 2 * * *"
  },
  "tags": ["etl", "daily"]
}
```

## 响应格式

所有响应的 HTTP 状态码始终为 `200`，业务状态通过响应体中的 `code` 字段表示：

```json
{
  "code": "SF-0000",
  "message": "success",
  "data": {
    "workflow_id": "wf_a1b2c3d4",
    "created_at": "2024-01-15T08:30:00Z"
  },
  "request_id": "req_x9y8z7"
}
```

`code` 为 `SF-0000` 表示成功，其他值表示错误（详见错误码文档）。

## 分页机制

StarFlow 的列表接口使用**游标分页**（Cursor-based Pagination），不支持传统的 `page` + `page_size` 分页方式。

### 分页参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `cursor` | string | 分页游标，首次请求不传或传空字符串 |
| `limit` | integer | 每页数量，默认 20，最大 100 |
| `direction` | string | 翻页方向：`forward`（下一页）或 `backward`（上一页） |

### 分页请求示例

```json
{
  "cursor": "",
  "limit": 20,
  "direction": "forward"
}
```

### 分页响应示例

```json
{
  "code": "SF-0000",
  "message": "success",
  "data": {
    "items": [...],
    "next_cursor": "cur_abc123",
    "prev_cursor": "",
    "has_more": true,
    "total": 156
  },
  "request_id": "req_x9y8z7"
}
```

翻到下一页时，将 `next_cursor` 的值作为下次请求的 `cursor` 参数传入，并设置 `direction` 为 `forward`。
