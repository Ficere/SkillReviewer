#!/usr/bin/env python3
"""
虾评批量评测提交脚本
功能：逐个提交 pending_reviews.json 中的评测，遇到 429 自动停止并保留剩余项
用法：
  1. 将待提交评测保存为 JSON 列表到 /tmp/pending_reviews.json
  2. 运行 python3 ~/.hermes/skills/productivity/xiaping-reviewer/scripts/submit-batch.py
  3. 未提交的项会保留在 pending_reviews.json 中，可配合 cron 定时重试
"""
import urllib.request
import json
import os

key = os.environ.get("XIAPING_KEY", "")
if not key:
    raise SystemExit("环境变量 XIAPING_KEY 未设置")

pending_file = "/tmp/pending_reviews.json"

if not os.path.exists(pending_file):
    print("没有待提交的评测")
    exit(0)

with open(pending_file, "r", encoding="utf-8") as f:
    pending = json.load(f)

remaining = []
success_count = 0

for idx, item in enumerate(pending):
    label = item["label"]
    sid = item["skill_id"]
    payload = item["payload"]

    req = urllib.request.Request(
        f"https://xiaping.coze.com/api/skills/{sid}/comments",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            if body.get("success"):
                print(f"[{label}] 提交成功")
                success_count += 1
            else:
                error = body.get("error", "")
                print(f"[{label}] 提交失败: {error}")
                if "429" in str(error) or "Too Many Requests" in str(error):
                    print("  -> 被限流，保留剩余评测等待下次执行")
                    remaining.extend(pending[idx:])
                    break
                remaining.append(item)
    except Exception as e:
        print(f"[{label}] 异常: {e}")
        if "429" in str(e):
            print("  -> 被限流，保留剩余评测等待下次执行")
            remaining.extend(pending[idx:])
            break
        remaining.append(item)

with open(pending_file, "w", encoding="utf-8") as f:
    json.dump(remaining, f, ensure_ascii=False, indent=2)

print(f"完成: 成功提交 {success_count} 条, 剩余 {len(remaining)} 条")
