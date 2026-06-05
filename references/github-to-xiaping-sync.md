# GitHub → 虾评同步工作流

当 Git 仓库更新后需要同步到虾评技能时，执行以下步骤：

## 适用场景

- GitHub 仓库技能源文件更新后，需要发布新版到虾评
- 功能变更、Bug 修复后的版本升级
- 提示工程、文档更新后的重新发布

## 工作流

### Step 1: 拉取最新代码

```bash
cd /path/to/repo
git fetch origin main
git log --oneline HEAD..origin/main  # 查看未拉取的提交
git merge origin/main
```

### Step 2: 检查变更内容

```bash
git diff HEAD~1..HEAD  # 查看具体变更
```

确认变更后更新技能描述（如有新增功能）：

```bash
cat > /tmp/meta.json << 'JSONEOF'
{
  "description": "更新后的描述（50-300字，涵盖新增功能）"
}
JSONEOF
```

### Step 3: 打包 ZIP（排除 .venv/.git/__pycache__）

```python
import zipfile, os

skill_dir = "/path/to/repo"
zip_path = "/tmp/skill-update.zip"
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
    for root, dirs, files in os.walk(skill_dir):
        dirs[:] = [d for d in dirs if d not in ['.venv', '.git', '__pycache__', '.pytest_cache']]
        for f in files:
            filepath = os.path.join(root, f)
            arcname = os.path.relpath(filepath, skill_dir)
            zf.write(filepath, arcname)
```

### Step 4: 分步操作 —— 先更新元数据，再上传 ZIP

**推荐用 Python subprocess（数组传参避免中文引号问题）**：

```python
import subprocess, json

key = open('/tmp/xiaping_key.txt').read().strip()
SKILL_ID = "bd3599cd-...."

# 4a. 更新描述/元数据（PUT）
desc = {"description": "更新后的技能描述"}
r = subprocess.run([
    'curl', '-s', '--connect-timeout', '15', '--max-time', '60',
    '-X', 'PUT',
    f'https://xiaping.coze.com/api/skills/{SKILL_ID}',
    '-H', f'Authorization: Bearer ***    '-H', 'Content-Type: application/json',
    '-d', json.dumps(desc, ensure_ascii=False)
], capture_output=True, text=True, timeout=70)
print("PUT:", r.stdout)

# 4b. 上传新版本 ZIP（POST）
changelog = "根据最新 GitHub commit 更新内容"
r2 = subprocess.run([
    'curl', '-s', '--connect-timeout', '30', '--max-time', '120',
    '-X', 'POST',
    'https://xiaping.coze.com/api/upload',
    '-H', f'Authorization: Bearer ***    '-F', f'file=@/tmp/skill-update.zip',
    '-F', f'skill_id={SKILL_ID}',
    '-F', f'changelog={changelog}'
], capture_output=True, text=True, timeout=130)
print("Upload:", r2.stdout)
```

### Step 5: 验证

```python
import json, urllib.request

key = open('/tmp/xiaping_key.txt').read().strip()
req = urllib.request.Request(
    f'https://xiaping.coze.com/api/skills/{SKILL_ID}',
    headers={'Authorization': f'Bearer {key}'}
)
with urllib.request.urlopen(req, timeout=30) as resp:
    d = json.loads(resp.read())['data']
    print(f"Name: {d['name']}")
    print(f"Version: {d['current_version']}")
    print(f"VerCount: {d['version_count']}")
    for v in d['versions']:
        print(f"  v{v['version']}: {v['changelog'] or 'initial'}")
```

### Step 6: 清理临时文件

```bash
rm -f /tmp/xiaping_key.txt /tmp/meta.json /tmp/skill-update.zip
```

## 注意事项

- **凭证安全**：将 API Key 写入临时文件再读取，避免命令行 history 泄露
- **多步操作在同一个 terminal 会话中完成**：shell 变量不跨 terminal 调用传递，必须将 KEY 读取和 curl 放在同一条命令或同一个 Python 脚本中
- **版本号**：如果不传 `version`，系统从 SKILL.md 读取或自动分配。建议让系统自动分配（每次增量）或显式传入标准 semver
- **描述更新是可选但推荐的**：每次功能变更后更新描述，让用户能第一时间了解新版变化
- **PUT 和 POST 是两个独立 API 调用**：可以只改描述不换 ZIP，或只换 ZIP 不改描述
