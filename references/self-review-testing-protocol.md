# Self-Review Testing Protocol (自动化/集成型技能)

> 当自评模式 Step 3 的目标技能包含可独立运行的 Python 脚本时，使用此协议进行实际测试。验证于 `markdown-to-pdf-tech` 技能（2026-06-05）。

## 环境准备

在 PEP 668 保护的 Debian/Ubuntu 系统（无 pip、无 venv）上，使用 uv 替代 pip：

```bash
# 测试命令模板
uv run --with-requirements requirements.txt python3 scripts/script.py <args>
```

uv 的优势：无需 sudo，不污染系统 Python，自动隔离依赖。

如果 uv 不可用，备选方案：
- `pip install --user --break-system-packages`（PEP 668 覆盖）
- Docker 容器内测试
- 系统包管理器安装：`apt install python3-<pkgname>`

## 测试序列（按优先级）

### 1. HTML-only 降级测试（最低依赖墙）

```bash
uv run --with-requirements requirements.txt python3 script.py input.md --html-only --output /tmp/test_output
```

- 预期：输出 `test_output.html`，样式完整，不含 PDF 依赖错误
- 验证：文件存在，非空，含 CSS/HTML 结构

### 2. 标准 PDF 管线测试

```bash
uv run --with-requirements requirements.txt python3 script.py input.md --style <style> --output /tmp/test_pdf
```

- 预期：输出 PDF 文件，可被 `pypdf.PdfReader` 打开
- 记录：页数、文件大小、metadata（Title/Author）

### 3. 多风格变体测试

至少测试 2-3 个不同风格参数组合：

```bash
# 风格 A + 紧凑密度
uv run ... --style deep-blue --density compact --toc

# 风格 B + 宽松密度 + 无目录
uv run ... --style slate-minimal --density spacious --no-toc

# 空品牌信息（验证中性输出）
uv run ... --style bio-ai --team-name "" --slogan ""
```

### 4. 异常输入测试

| 场景 | 命令 | 预期行为 |
|------|------|----------|
| 不存在文件 | `script.py nonexistent.md` | exit code != 0，stderr 有错误信息，无 traceback |
| 无效参数 | `script.py input.md --style nonexistent` | argparse 报错，列出有效选项 |
| 空文件 | `echo -n > empty.md && script.py empty.md` | 页面数为 0 或极小，不崩溃 |

### 5. 文件结构审计

```bash
# 统计代码行数
find . -name '*.py' -not -path './.venv/*' | xargs wc -l

# 检查关键文件存在
ls -la SKILL.md README.md requirements.txt LICENSE
ls -la scripts/ references/ examples/ 2>/dev/null
```

## 记录模板

每项测试记录：

```
## 测试 N：<场景描述>
- 输入：<文件/参数>
- 命令：```bash ...```
- 输出：exit code N，文件大小 X KB，页数 N
- 结果：✅ / ❌ / ⚠️
- 备注：<任何异常>
```

## 评分校准依据

测试完成后，对照评分锚点（见 SKILL.md）判断星级：

- **5星自动化型**：脚本可靠运行，有 MISTAKES.md，所有场景测试通过，示例输出可作为评测截图展示
- **4星**：核心功能完整，但缺少工程落地文件（测试/MISTAKES/CI）
- **3星及以下**：脚本部分功能不可用，或文档与实测严重不符

## 已用此协议验证的技能

| 技能 | 日期 | 结果 |
|------|------|------|
| markdown-to-pdf-tech | 2026-06-05 | ✅ HTML+PDF 双输出通过，16 页 347KB，5 风格变体均正常，invalid input exit=2 |
