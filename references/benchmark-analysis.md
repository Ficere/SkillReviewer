# 标杆技能分析：全网新闻聚合助手

> 4.90星 | 26017下载 | 官方(official)
> 用于标定5星技能的质量标杆

## 文件结构（134KB ZIP包）

```
news-aggregator-skill/
├── SKILL.md                 → 6KB，主技能定义，3步通用工作流
├── README.md                → 5KB，项目介绍
├── MISTAKES.md              → 6KB，**主要**：记录实际踩过的4个坑
├── requirements.txt         → 24B，依赖清单
├── templates.md             → 3KB，交互式菜单模板
├── implementation_plan.md   → 2KB，实施计划
├── .agent/workflows/        → 日常简报工作流
├── scripts/
│   ├── fetch_news.py          → 30KB，主脚本，支持28源采集
│   ├── daily_briefing.py      → 8KB，日常简报自动化
│   ├── rss_parser.py          → 4KB
│   ├── fetch_hf_papers_playwright.py → 4KB
│   ├── fetch_bensbites.py     → 4KB
│   ├── fetch_generic_playwright.py → 3KB
│   ├── process_general_json.py → 2KB
│   ├── test_all_sources.py    → 5KB，测试脚本
│   └── debug_hf_detail.py     → 2KB
├── instructions/            → 6个场景指令文件
│   ├── briefing_general.md
│   ├── briefing_finance.md
│   ├── briefing_tech.md
│   ├── briefing_social.md
│   ├── briefing_ai_daily.md
│   └── briefing_github.md
└── reports/                 → 数十个真实运行报告
    ├── 2026-01-24/
    │   ├── global_briefing_2045.md
    │   ├── global_briefing_2100.md
    │   └── ...
    └── 2026-01-25/
        └── ...
```

## 高分特征

### 1. MISTAKES.md：诚实记录错误
- 4个真实踩坑案例
- 每个含：错误现场 → 根因分析 → 修复方案 → 代码片段
- 例：时间格式错误导致新闻“1小时前”实际是12小时前

### 2. 28个数据源统一管理
- 通用3步工作流：采集 → 生成报告 → 保存展示
- 源特定适配表（Hacker News必含Discussion链接、GitHub显示Stars等）

### 3. 严格的防幻觉规则
- "Only use data from the JSON. Never invent news items."
- "Use simple SVO sentences. Do not fabricate causal relationships."

### 4. 智能关键词扩展
- "AI" → "AI,LLM,GPT,Claude,Agent,RAG,DeepSeek"
- 自动扩展同义词，提升检索率

### 5. 6个场景简报profile
- general / finance / tech / social / ai_daily / reading_list
- 每个profile对应一个instructions文件

### 6. 真实运行记录
- reports/目录下有数十个真实生成的日报
- 证明技能不是纸面设计，而是真正跑过的

## 与 trial 技能的常见差距

> ⚠️ **注意**：此标杆是**自动化/集成型**技能（数据采集→处理→输出）。对于**提示驱动型**技能（如文本润色、创意写作、角色扮演），"文件完整度"和"运行记录"的预期应不同——提示驱动型的好技能可能只有单一的 SKILL.md，但提示质量高、输出稳定即可。

| 维度 | 标杆(5星) | 常见trial技能问题 |
|---|---|---|
| 文件完整度 | 134KB，含脚本/指令/运行记录 | 几百KB，只有SKILL.md（若为提示驱动型，这不一定是问题） |
| 错误管理 | MISTAKES.md记录实际问题 | 完全不提 |
| 多场景适配 | 6个profile覆盖不同用途 | 单一场景，无分支 |
| 可落地性 | requirements.txt + 安装说明 | 无安装说明，脚本缺失（仅自动化型为缺陷） |
| 运行记录 | 数十个真实报告存档 | 无运行记录 |
| 防幻觉 | 强制约束、简单SVO句 | 无约束，容易乱编 |

## 评分锚点对照

> ⚠️ **此锚点仅适用于自动化/集成型技能。** 对于提示驱动型技能，请参考 SKILL.md 中「质量校准与标杆对照」里对应的提示驱动型特征列。

根据标杆，建议采用以下锚点：

| 星级 | 标准 | 相当于标杆的什么水平 |
|---|---|---|
| **5星** | 无明显问题，可直接用于生产 | 接近标杆水平：多场景适配、错误记录、真实运行记录 |
| **4星** | 有小缺陷，不影响核心功能 | 核心完整但少工程化文件、框架过重有溢出风险 |
| **3星** | 可用但有明显不足 | 核心功能可用，但有虚假声明、输出不稳定 |
| **2星** | 核心功能虚假声明 | 文档声称的功能在技能包中完全不存在 |
| **1星** | 基本不可用 | 输出混乱，无法完成基础任务 |
