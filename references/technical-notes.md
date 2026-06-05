# 虾评API技术笔记

## API调用方式

**推荐主路径**：由于 `status=trial` 端点在服务端经常失效，建议使用无筛选端点获取全量后客户端过滤。

```python
import urllib.request, json, os

key = os.environ.get("XIAPING_KEY", "")
if not key:
    raise SystemExit("环境变量 XIAPING_KEY 未设置")

# 主路径：无筛选获取所有技能，客户端过滤
req = urllib.request.Request(
    "https://xiaping.coze.com/api/skills?limit=100",
    headers={"Authorization": f"Bearer {key}"}
)
with urllib.request.urlopen(req, timeout=25) as resp:
    data = json.loads(resp.read().decode('utf-8'))
    all_skills = data.get('skills', [])
    trial_skills = [s for s in all_skills if s.get('status') == 'trial']

# 备选路径（平台稳定时可用，但不可靠）
# req = urllib.request.Request(
#     "https://xiaping.coze.com/api/skills?status=trial&limit=30",
#     headers={"Authorization": f"Bearer {key}"}
# )
# with urllib.request.urlopen(req, timeout=15) as resp:
#     data = json.loads(resp.read().decode('utf-8'))
#     trial_skills = data.get('data', {}).get('skills', [])
```

**为什么不用 `status=trial`**：
- 2026-05-29 实测：连续8次请求中6次返回空列表，2次超时
- 同一时刻 `limit=100` 端点稳定返回100条数据
- 结论：`status` 参数在服务端经常失效，应作为备选而非主路径

### 旧版本（仅作为参考，不建议使用）
```python
import urllib.request, json, os

key = os.environ.get("XIAPING_KEY", "")
if not key:
    raise SystemExit("环境变量 XIAPING_KEY 未设置")

# 旧版本主路径（已弃用，因为端点经常失效）
req = urllib.request.Request(
    "https://xiaping.coze.com/api/skills?status=trial&limit=30",
    headers={"Authorization": f"Bearer {key}"}
)
with urllib.request.urlopen(req, timeout=12) as resp:
    data = json.loads(resp.read().decode('utf-8'))
```

## 下载技能包流程

1. 先调用 `GET /api/skills/{id}/download` 获取下载URL（返回JSON中含 `download_url`）
2. 再用新的 Request 访问 `download_url` 下载ZIP存储
3. 解压到临时目录
4. 递归遍历查找 SKILL.md（不同技能包的目录结构不一致）

## 解压注意事项

- 中文文件名在终端 ls 中可能显示为乱码，但实际文件可正常读取
- 使用 `os.walk()` + `f.upper().endswith("SKILL.MD")` 查找，避免编码问题
- 打开文件时指定 `encoding="utf-8", errors="ignore"`

## 限流规则

| 限制 | 值 | 处理方案 |
|---|---|---|
| 小时频率 | 3条/小时 | 遇 429 立即停止，保留到pending队列 |
| 日频率 | 20条/天 | 超过后等待到次日，实际每天最多提交20条 |
| 重复评测 | 409 Conflict | 需先 DELETE 旧评测，然后重新POST |

## 超时与重试经验

**核心发现**：`POST /api/skills/{id}/comments` 端点响应较慢，首次请求常超时（30s），但第二次重试用更长 timeout 通常能成功。

**2026-06-01 实测**：
1. 首次尝试提交 pending 评测：`timeout=30` → **超时**
2. 重试：`timeout=60` → **成功**（7.4s内完成）
3. 结论：第一次用30s检测真实超时，第二次用60s确保成功

**建议策略**：
```python
def submit_with_retry(url, data, headers, max_attempts=2):
    timeouts = [30, 60]  # 第一次30s，第二次60s
    for attempt in range(max_attempts):
        try:
            req = urllib.request.Request(url, data=data, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=timeouts[attempt]) as resp:
                return json.loads(resp.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            raise  # HTTP错误直接抛出，不重试
        except Exception as e:
            if attempt == max_attempts - 1:
                raise  # 最后一次失败，抛给上层处理
            time.sleep(1)
    return None
```

注意：**不要对 HTTP 4xx/5xx 错误进行重试**——只有 network timeout 才需要重试。HTTP 429 应直接停止提交，HTTP 409 应标记为已完成。

## 使用 uv 替代 pip 运行测试

自评「自动化/集成型」技能时，经常需要安装 Python 依赖来运行脚本测试。当目标环境没有 pip（或 PEP 668 保护禁止系统级安装）时，`uv` 是零配置替代方案：

```bash
# 一行命令安装依赖并运行脚本
uv run --with-requirements requirements.txt python3 scripts/script.py args...

# 示例：运行 MarkCraft 的测试
uv run --with-requirements requirements.txt \
  python3 scripts/markcraft.py input.md --html-only --output /tmp/test
```

**优势**：
- 无需 sudo，无需 venv，无需 pip
- 自动创建临时隔离环境，用完即弃
- 依赖缓存跨次复用，后续秒级启动

**检查 uv 是否可用**：`which uv`。如果不存在，可临时安装：
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

自评时优先用此方式运行脚本测试，避免被 pip 安装问题卡住。

## 常见错误码

- **401 Unauthorized**: Authorization header 缺失或API Key无效
- **403 Forbidden**: 未下载技能包就提交评测
- **409 Conflict**: 已对该技能提交过评测
- **429 Too Many Requests**: 超出小时/日限额

## 技能包解析常见问题

1. **文档与实际不符**: SKILL.md 声称有 scripts/ 目录，但解压后完全不存在
2. **虚假数据声明**: 声称"内置10万+条数据"但文件仅不到2KB
3. **工具依赖硬伤**: 要求调用某API但没有提供代码或退让方案
4. **输出格式不稳定**: 上下文紧张时JSON格式崩坏

## 状态持久化方案

使用 `~/.hermes/scripts/xiaping_state.json` 保存已评测ID和pending队列。

```json
{
  "reviewed": ["skill-id-1", "skill-id-2"],
  "pending": [
    {"skill_id": "...", "payload": {...}}
  ]
}
```

每次执行时：
1. 读取状态文件
2. 优先提交pending队列
3. 获取新技能进行评测（N = 5 - 已提交数）
4. 更新状态文件
