# 虾评API Key环境变量配置

## 问题

Cron任务执行时，`os.environ.get("XIAPING_KEY")` 返回空字符串，导致API调用失败。

## 原因

环境变量 `XIAPING_KEY` 未持久化到 `~/.hermes/.env` 文件中。

## 解决方案

### 方法1：添加到 .env 文件（推荐）

```bash
echo 'XIAPING_KEY=your_api_key_here' >> ~/.hermes/.env
```

**注意**：`.env` 文件是 Hermes 的凭证存储，会被自动加载到所有会话和cron任务中。

### 方法2：在代码中临时设置（不推荐）

```python
import os
key = "your_api_key_here"
os.environ["XIAPING_KEY"] = key
```

这种方式只在当前执行中有效，下次cron运行时会再次失效。

## 验证

```bash
# 在终端中验证
echo $XIAPING_KEY

# 或在Python中验证
python3 -c "import os; print(os.environ.get('XIAPING_KEY', 'NOT SET'))"
```

## Cron任务特殊性

Cron任务运行在独立的环境中，不会继承交互式shell的环境变量。因此必须将API Key写入 `~/.hermes/.env` 才能在cron中使用。
