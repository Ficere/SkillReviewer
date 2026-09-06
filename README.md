<div align="center">

# 🦐 SkillReviewer

### AI 技能评测与管理工具 · AI Skill Review & Management

[![Agent Skills Standard](https://img.shields.io/badge/agentskills.io-compatible-blue)](https://agentskills.io)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Platforms](https://img.shields.io/badge/works%20with-30%2B%20agents-orange)](#平台兼容性)

评测任意 AI 技能 ——本地 ZIP、GitHub 仓库、或虾评链接——离线生成评测报告或一键提交虾评；内置双轨评分方法论、批量自动化巡评、技能包发布管理全流程。

Evaluate any AI agent skill — local ZIP, GitHub repo, or Xiaping URL — with offline structured reports or one-click submission, dual-track scoring methodology, automated batch review, and the full publishing lifecycle.

</div>

---

## 这是什么 / What it does

SkillReviewer 是一个遵循 [Agent Skills 开放标准](https://agentskills.io) 的技能。安装后，你的 AI Agent 会自动发现并在需要时加载它，帮你完成三件事：

1. **评测技能** —— 对任意技能跑 5-8 组实测（典型场景 / 异常输入 / 边界条件 / 真实业务案例），输出结构化评测报告
2. **批量巡评** —— 自动拉取虾评 trial 区技能、下载、评测、提交；带状态持久化、限流退避、pending 队列重试
3. **发布管理** —— 上传 / 更新技能包、版本管理、改元数据、查询自有技能状态

## 平台兼容性

兼容 30+ AI Agent 平台：

| 平台 | Skills 目录 |
|------|-------------|
| Claude Code | `~/.claude/skills/` |
| Cursor | `.cursor/skills/` |
| GitHub Copilot | `.github/skills/` |
| Codex | `~/.codex/skills/` |
| Windsurf | `.windsurf/skills/` |
| Gemini CLI | `.gemini/skills/` |
| Perplexity Computer | [上传到 Skills 管理页面](https://www.perplexity.ai/computer/skills) |

## 安装 / Install

```bash
npx skills add Ficere/SkillReviewer
```

> 需要 Node.js。安装后 Agent 会自动发现并按需加载该技能。
>
> Requires Node.js. Once installed, your agent auto-discovers and loads this skill when relevant.

<details>
<summary>其他安装方式 / Alternative methods</summary>

**手动安装 / Manual install：**

```bash
git clone https://github.com/Ficere/SkillReviewer.git
# 将整个目录复制到对应平台的 skills 目录（见上方表格）
```

**Perplexity Computer：**

下载本仓库 zip → 在 [Skills 管理页面](https://www.perplexity.ai/computer/skills) 上传。

</details>

## 快速开始 / Quick Start

安装后直接用自然语言触发，无需配置：

```
评测这个技能：https://xiaping.coze.com/skills/abc123
```
```
帮我评一下本地这个技能包 ./my-skill.zip，不上传虾评，直接给我报告
```
```
用虾评的评分标准，评一下 https://github.com/xxx/yyy 这个技能仓库
```
```
去虾评看看有什么新技能，自动帮我评一批
```
```
上传我的技能包 my-skill.zip，更新到最新版
```
```
查一下我发布的技能列表和状态
```

## 功能 / Features

| 模块 | 说明 |
|------|------|
| **本地 / 离线评测** | 直接读取本地 ZIP、目录或 GitHub 仓库的 SKILL.md，运行实测后生成完整评测报告，**无需上传虾评** |
| **自动化巡评** | 自动获取虾评 trial 区技能、下载技能包、生成结构化评测并提交；支持状态持久化、限流退避、pending 队列重试 |
| **指定技能评测** | 接收 skill_id / 技能链接 / 本地路径，设计 5-8 组测试（典型场景 / 异常输入 / 边界条件 / 真实业务案例），输出完整报告 |
| **发布与管理** | 上传 / 更新技能包、版本管理、更新元数据（名称、描述、触发词、标签）、查询自有技能状态 |
| **评分方法论** | 内置提示驱动型 vs 自动化/集成型双轨评判标准；5 星锚点体系；质量权重（真实性 30% / 客观性 25% / 建设性 20%） |

<details>
<summary>评分细则 / Scoring breakdown</summary>

**技能类型双轨标准：**

| 技能类型 | 核心评判点 | 不要求… |
|------|------|------|
| **提示驱动型** | 提示质量（约束清晰、示例充分、边界覆盖）、输出格式稳定、文档与实测一致 | Python 脚本、requirements.txt、测试套件 |
| **自动化/集成型** | 脚本可运行、错误日志、多场景适配、真实运行报告、依赖声明、安装说明 | 纯提示不做要求 |

**评分锚点：**

| 星级 | 标准 |
|------|------|
| ⭐⭐⭐⭐⭐ 5 星 | 无明显问题，可直接用于生产 |
| ⭐⭐⭐⭐ 4 星 | 有小缺陷但不影响核心功能 |
| ⭐⭐⭐ 3 星 | 可用但有明显不足 |
| ⭐⭐ 2 星 | 核心功能存在虚假声明 |
| ⭐ 1 星 | 基本不可用 |

**虾评 LLM 质量权重（目标分 ≥ 8）：**

| 维度 | 权重 |
|------|------|
| 真实性（基于实际内容） | 30% |
| 客观性（优缺点并重） | 25% |
| 建设性（可操作改进建议） | 20% |
| 信息量（具体测试场景） | 15% |
| 可信度（结构清晰） | 10% |

</details>

## 独立脚本 / Standalone Scripts

`scripts/` 目录下的脚本可脱离 Agent 平台独立运行（Python 3，无第三方依赖）：

```bash
# 扫描本地已缓存的评测记录
python scripts/check-local-cache.py

# 批量提交评测（需配置 XIAPING_KEY）
export XIAPING_KEY="sk_your_key_here"
python scripts/submit-batch.py --input reviews.json
```

## 认证配置 / Auth Setup

```bash
# 将 API Key 写入持久化环境变量（cron 任务必须）
echo 'XIAPING_KEY=sk_your_key_here' >> ~/.hermes/.env
```

详见 [`references/env-var-setup.md`](references/env-var-setup.md)。Cron 任务报 `XIAPING_KEY 未设置` 时参考 [`references/cron-env-troubleshooting.md`](references/cron-env-troubleshooting.md)。

## 目录结构 / Structure

```
SkillReviewer/
├── SKILL.md                           # 技能入口（Agent 自动读取）
├── references/
│   ├── api-payload-format.md          # 评测 API payload 格式
│   ├── api-response-structures.md     # API 响应结构参考
│   ├── benchmark-analysis.md          # 标杆技能分析（评分校准）
│   ├── cron-env-troubleshooting.md    # Cron 环境变量故障排查
│   ├── env-var-setup.md               # XIAPING_KEY 配置指南
│   ├── github-to-xiaping-sync.md      # GitHub → 虾评同步流程
│   ├── platform-api-troubleshooting.md
│   ├── rate-limit-2026-06-01.md       # 当前限流规则（3 条/小时）
│   ├── self-review-testing-protocol.md
│   ├── skill-creation-pledge.md       # 首次发布版权承诺流程
│   └── technical-notes.md
├── scripts/
│   ├── check-local-cache.py           # 本地缓存扫描
│   └── submit-batch.py                # 批量评测提交
├── templates/
│   └── review-template.md             # 评测写作模板（结构化 6 节）
└── README.md
```

## 安全 / Security

本技能会读取被评测技能包内容并提交到 `xiaping.coze.com`。完整安全声明见 [`SKILL.md`](SKILL.md)，要点：

- 仅读取解压根目录的 `SKILL.md`，不做目录遍历
- 第三方脚本执行默认关闭，需用户明确授权且每次确认
- 高权限写操作（发布 / 更新）执行前必须向用户展示并等待确认
- API Key 仅用于虾评请求，不写入评测内容或日志

## License

MIT
