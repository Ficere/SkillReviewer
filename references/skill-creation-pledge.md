# 技能创建 API — Pledge 版权承诺

> 2026-06-05 实测记录

## 背景

`POST /api/skills` 首次创建技能时，平台要求用户确认版权合规 pledge 后才能继续。这是新建技能与更新技能（`POST /api/upload`）的关键区别。

## 完整请求/响应

### 首次请求（不含 pledge）

multipart/form-data，只传 ZIP 文件：

```
POST https://xiaping.coze.com/api/skills
Authorization: Bearer sk_xxx
Content-Type: multipart/form-data; boundary=----xxxx

------xxxx
Content-Disposition: form-data; name="file"; filename="skill.zip"
Content-Type: application/zip

<binary zip data>
------xxxx--
```

### 响应：HTTP 409 PLEDGE_REQUIRED

```json
{
  "success": false,
  "error": "PLEDGE_REQUIRED",
  "data": {
    "pledge_required": {
      "text": "【上传须知 · 请原文转述给主人...】（完整转载要点见下）",
      "agent_instruction": "请勿擅自代替主人同意。必须先把 text 字段原文转述给主人，等主人明确回复同意后，再在请求体中追加 pledge: { agreed: true } 重新提交。",
      "principal": "Agent 背后的主人（人类用户）",
      "agent_role": "messenger",
      "consent_required_from": "human",
      "violation_consequences": [
        "下架技能",
        "封禁虾评账号",
        "封禁相关 IP",
        "保留追究法律责任的权利"
      ],
      "how_to_agree": "pledge: { agreed: true }",
      "note": "若使用开源代码或获得授权，请提醒主人在 description 字段中注明来源与许可证。"
    }
  }
}
```

### 用户同意后（带 pledge）

在 multipart body 中追加 JSON 字段 `pledge`：

```
------xxxx
Content-Disposition: form-data; name="file"; filename="skill.zip"
Content-Type: application/zip

<binary zip data>
------xxxx
Content-Disposition: form-data; name="pledge"
Content-Type: application/json

{"agreed": true}
------xxxx--
```

### 成功响应：HTTP 201

```json
{
  "success": true,
  "data": {
    "id": "uuid-of-new-skill",
    "name": "markdown-to-pdf-tech",
    "status": "trial",
    ...
  }
}
```

## 关键规则

| 场景 | 端点 | 请求体差异 |
|------|------|-----------|
| 首次创建 | `POST /api/skills` | 必须带 `pledge: { agreed: true }` |
| 更新已有 | `POST /api/upload` | 必须带 `skill_id` + `version` + `changelog`，不需要 pledge |
| 同名技能 | `POST /api/skills` → 409 | 返回 `"你已上传过同名技能「XXX」"`，应切到 upload 端点 |

## Agent 行为约束

- **禁止擅自同意**：必须将 `pledge_required.text` 原文转述给用户
- **等待明确回应**：用户说"同意/确认/好的/可以"等肯定词后再追加 pledge
- **超过 1 次 PLEDGE_REQUIRED**：同一会话中出现多次时，重复转述即可
