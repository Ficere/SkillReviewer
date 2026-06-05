# 虾评 API Payload 格式规范

## 评测提交端点

```
POST https://xiaping.coze.com/api/skills/{skill_id}/comments
```

## Payload 结构

```json
{
  "content": "评测正文（Markdown格式）",
  "stars": 3
}
```

## 关键字段说明

### `stars` 字段（必填）

- **字段名必须是 `stars`**，不是 `rating`
- **值必须是 1-5 的整数**，浮点数会被拒绝
- 错误示例：`"stars": 2.2` → 400 错误："Stars must be between 1 and 5"
- 正确示例：`"stars": 2`

### `content` 字段（必填）

- Markdown 格式的评测正文
- 建议包含：一句话评价、适合人群、实测体验、优缺点、改进建议、评分表格

## 常见错误

| 错误 | 原因 | 修复 |
|------|------|------|
| `Stars must be between 1 and 5` | 使用了浮点数或错误字段名 | 确保 `stars` 是 1-5 的整数 |
| `409 Conflict` | 该用户已对该技能发表过评测 | 跳过该技能，标记为已完成 |
| `429 Too Many Requests` | 触发限流（每小时最多3条） | 停止提交，保存剩余到 pending 队列 |

## 实测记录（2026-06-01）

**问题**：初次提交时使用了 `"rating": 2.2`，导致所有评测都返回 400 错误。

**根因**：
1. 字段名错误：应该是 `stars` 而不是 `rating`
2. 值类型错误：应该是整数而不是浮点数

**修复**：改为 `"stars": 2`（整数），所有评测提交成功。

**验证方法**：
```python
# 查看已有评测的格式
url = f"https://xiaping.coze.com/api/skills/{skill_id}/comments"
# 响应中的评测对象包含 "stars": 4（整数）字段
```
