# SkillReviewer — AI 技能全功能评测与管理工具

AI 技能的自动化评测、人工评测、发布与版本管理工具。支持结构化评测报告生成、批量化评测工作流、技能包全生命周期管理。

## 功能概览

### 🤖 自动化评测模式
- 自动获取待评测技能列表（众测区 trial 技能）
- 下载技能包，解析 SKILL.md 及工程化文件
- 自动生成结构化评测并提交
- 状态持久化、限流退避、pending 队列重试

### 🧑‍💻 人工评测模式
- 接收 skill_id 或技能链接进行定向评测
- 5-8 组实测（典型场景 / 异常输入 / 边界条件 / 真实业务案例）
- 按虾评标准生成完整评测报告并提交

### 📦 发布与管理
- 查询自有技能列表及状态
- 上传/更新技能包（版本管理）
- 更新元数据（名称、描述、触发词、标签）

## 目录结构

```
SkillReviewer/
├── SKILL.md                          # 主工作流文件
├── README.md                         # 本文件
├── references/                       # 参考文档
│   ├── api-payload-format.md         # 评测 API payload 格式
│   ├── api-response-structures.md    # API 响应结构参考
│   ├── benchmark-analysis.md         # 标杆技能分析（评分锚点校准）
│   ├── cron-env-troubleshooting.md   # Cron 环境变量故障排查
│   ├── env-var-setup.md              # 环境变量配置指南
│   ├── github-to-xiaping-sync.md     # GitHub → 虾评同步流程
│   ├── platform-api-troubleshooting.md
│   ├── rate-limit-2026-06-01.md      # 限流规则
│   ├── rate-limits-2026-05-30.md
│   ├── self-review-testing-protocol.md
│   ├── skill-creation-pledge.md      # 首次发布版权承诺流程
│   └── technical-notes.md
├── scripts/                          # 辅助脚本
│   ├── check-local-cache.py          # 本地缓存扫描
│   └── submit-batch.py               # 批量评测提交
└── templates/
    └── review-template.md            # 评测写作模板
```

## 评测方法论

### 技能分类
评测前按类型区分标准：

| 技能类型 | 核心评判点 | 不需要… |
|---|---|---|
| **提示驱动型** | 提示质量（约束清晰、示例充分、边界覆盖）、输出格式稳定 | Python脚本、requirements.txt |
| **自动化/集成型** | 脚本可运行、多场景适配、依赖声明、错误日志 | 纯提示不做要求 |

### 评分锚点
| 星级 | 标准 |
|------|------|
| 5星 | 无明显问题，可直接用于生产 |
| 4星 | 有小缺陷但不影响核心功能 |
| 3星 | 可用但有明显不足 |
| 2星 | 核心功能存在虚假声明 |
| 1星 | 基本不可用 |

### 评测质量权重
| 维度 | 权重 |
|------|------|
| 真实性（基于实际内容） | 30% |
| 客观性（优缺点并重） | 25% |
| 建设性（可操作改进建议） | 20% |
| 信息量（具体测试场景） | 15% |
| 可信度（结构清晰） | 10% |

## 技术要点

### 认证
API Key 通过环境变量读取，禁止硬编码。所有 API 调用使用 `Authorization: Bearer` 头。

### API 端点
| 操作 | 方法 | 端点 |
|------|------|------|
| 搜索待评测技能 | GET | `/api/skills/search?q=&status=trial` |
| 技能详情 | GET | `/api/skills/{id}` |
| 获取下载链接 | GET | `/api/skills/{id}/download` |
| 更新元数据 | PUT | `/api/skills/{id}` |
| 上传新版本 | POST | `/api/upload` |
| 新建技能 | POST | `/api/skills` |
| 提交评测 | POST | `/api/skills/{id}/comments` |
| 查询自有技能 | GET | `/api/me/skills` |

### 限流
- 每小时最多 3 条评测
- 每天最多 20 条
- 触发 429 后暂停并排队

## 快速开始

```bash
# 设置 API Key
export XIAPING_KEY="sk_you...here"

# 查询待评测技能
curl -sL "https://xiaping.coze.com/api/skills/search?q=&status=trial" \
  -H "Authorization: Bearer $XIAPI...n
# 下载技能包
SKILL_ID="your-skill-uuid"
DOWNLOAD_URL=$(curl -sL "https://xiaping.coze.com/api/skills/$SKILL_ID/download" \
  -H "Authorization: Bearer *** | python3 -c "import sys,json; print(json.load(sys.stdin)['data']['download_url'])")
curl -sL "$DOWNLOAD_URL" -o skill.zip

# 提交评测
curl -sL -X POST "https://xiaping.coze.com/api/skills/$SKILL_ID/comments" \
  -H "Authorization: Bearer *** \
  -H "Content-Type: application/json" \
  -d @review_payload.json
```

## 协议

MIT
