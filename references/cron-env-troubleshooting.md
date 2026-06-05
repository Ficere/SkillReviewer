# Cron任务环境变量故障排查

## 问题症状

Cron任务执行时报错：
```
环境变量 XIAPING_KEY 未设置
```

或任务输出 `[SILENT]`，日志显示环境变量缺失。

## 根本原因

Cron任务运行在**独立的最小化环境**中，不继承交互式shell的环境变量。即使在终端中 `echo $XIAPING_KEY` 能看到值，cron任务中也可能读不到。

## 诊断步骤

### 1. 确认 .env 文件存在且包含密钥

```bash
cat ~/.hermes/.env | grep XIAPING_KEY
```

**预期输出**：
```
XIAPING_KEY=xp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**如果输出为空**：密钥未写入 `.env` 文件，执行修复步骤。

### 2. 确认密钥格式正确

- 密钥应以 `xp_` 开头
- 长度通常为 32-64 字符
- 不应包含空格、引号或换行符

**错误示例**：
```bash
# 错误：多余的引号
XIAPING_KEY="xp_abc123"

# 错误：多余的空格
XIAPING_KEY = xp_abc123

# 正确
XIAPING_KEY=xp_abc123
```

### 3. 验证 Hermes 是否加载了 .env

```bash
# 在交互式会话中测试
python3 << 'EOF'
import os
print("XIAPING_KEY:", "SET" if os.environ.get("XIAPING_KEY") else "NOT SET")
EOF
```

如果显示 `NOT SET`，说明 Hermes 未正确加载 `.env` 文件。

## 修复方案

### 方案1：添加密钥到 .env（推荐）

```bash
# 如果 .env 文件不存在，先创建
touch ~/.hermes/.env
chmod 600 ~/.hermes/.env

# 添加密钥（替换 YOUR_API_KEY 为实际密钥）
echo 'XIAPING_KEY=YOUR_API_KEY' >> ~/.hermes/.env
```

**验证**：
```bash
grep XIAPING_KEY ~/.hermes/.env
```

### 方案2：重启 Hermes 服务（如果使用守护进程）

某些部署模式下，Hermes 作为后台服务运行，需要重启才能重新加载 `.env`：

```bash
# 根据实际部署方式选择
systemctl restart hermes  # systemd
supervisorctl restart hermes  # supervisor
pkill -f hermes && hermes daemon  # 手动重启
```

### 方案3：临时禁用cron任务，手动测试

```bash
# 禁用自动任务
hermes cron pause xiaping-trial-review

# 手动触发一次，观察输出
hermes cron run xiaping-trial-review

# 如果手动执行成功，重新启用
hermes cron resume xiaping-trial-review
```

## 历史案例

### 案例1：2026-05-31 环境变量丢失

**现象**：
- 2026-05-30 18:12:32 任务成功提交1条评测
- 2026-05-31 00:00:34 任务失败，报 `XIAPING_KEY 未设置`

**原因**：
- `.env` 文件在某次操作中被覆盖或重置
- 密钥未持久化到 `.env`，仅在交互式会话中临时设置

**解决**：
按方案1重新添加密钥到 `.env` 文件。

## 预防措施

1. **备份 .env 文件**：
   ```bash
   cp ~/.hermes/.env ~/.hermes/.env.backup
   ```

2. **定期验证**：
   在 cron 任务中添加预检步骤（已在 SKILL.md Step 0 中实现）

3. **监控告警**：
   如果连续3次任务输出 `[SILENT]`，检查环境变量配置

## 相关文档

- `references/env-var-setup.md` - 初次配置指南
- `references/rate-limits-2026-05-30.md` - API限流问题
- `references/platform-api-troubleshooting.md` - 平台API故障排查
