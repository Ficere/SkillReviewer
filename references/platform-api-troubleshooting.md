# 虾评平台 API 行为与故障诊断

## 端点

```
GET https://xiaping.coze.com/api/skills?status=trial&limit=50
GET https://xiaping.coze.com/api/skills?page=1&limit=50
GET https://xiaping.coze.com/api/skills/{skill_id}/download
POST https://xiaping.coze.com/api/skills/{skill_id}/comments
```

## 已知不稳定行为

| 现象 | 频率 | 根因判断 | 应对 |
|---|---|---|---|
| SSL 握手超时 (`_ssl.c:999`) | 偶发 | 服务端/网络不稳定 | 重试或等待 |
| 读取超时 (`The read operation timed out`) | 偶发 | 响应体过大或网络抖动 | 增大 timeout |
| 返回空列表 (`skills: []`) | 偶发 | 服务端负载高时状态过滤失效 | 换参数重试或跳过本次 |
| 返回 `total=0 trial=0` 但实际有众测技能 | **高频** | `status=trial` 过滤在服务端频繁失效 | **改用无筛选端点+客户端过滤** |

## 重要发现：status=trial 端点不可靠

**2026-05-29 实测记录**：
- `status=trial&limit=50` 连续8次请求：6次返回空列表，2次超时
- 同一时刻 `limit=100` 无筛选端点：稳定返回100条数据
- 结论：`status` 参数在服务端经常失效，不应作为唯一依赖

**2026-05-29 后续实测**：
- `limit=100` 分页获取约100个技能，全部为 `official` 状态，`trial` 数量为0
- 本地缓存的众测技能（skill_C/E/F/G）不在平台当前列表中（可能已下架或转态变更）
- 结论：平台众测区可能**确实为空**，而非过滤参数失效

**推荐策略**：
1. **最优路径**：`GET /api/skills/search?q=&status=trial&page={n}&limit=50` — 搜索端点对 trial 状态过滤最稳定，支持分页，可获取全部众测技能（实测可达 1500+）
2. **主路径**：`GET /api/skills?limit=100` 获取全部技能，客户端按 `status=='trial'` 过滤（仅获取 524 个 official 技能，无法覆盖 trial）
3. **备选路径**：`status=trial` 直接端点仅在平台稳定期作为快速通道使用
4. **手动择机**：当自动化任务连续3次以上因API空返回中断时，暂停cron，改由用户手动触发

### 搜索端点发现（2026-05-29）

**关键发现**：`/api/skills/search?q=&status=trial` 比 `/api/skills?status=trial` 稳定得多。

实测对比：
- `/api/skills?status=trial&limit=50`：连续8次请求，6次返回空列表，2次超时
- `/api/skills/search?q=&status=trial&limit=50`：稳定返回50个 trial 技能，分页可获取 1550+ 个
- 众测区实际总数：**10865 个**（浏览器页面确认），API 可获取约 1550 个

**原因分析**：搜索端点走独立索引，不受主列表缓存/分页限制影响。

**更新后的获取流程**：
```python
# 获取众测技能（推荐）
all_trial = []
for page in range(1, 50):
    url = f"https://xiaping.coze.com/api/skills/search?q=&status=trial&page={page}&limit=50"
    # ... 获取并累积
```

### 手动择机评测流程

当自动化不可用时，手动执行步骤：
1. 尝试 `limit=100` 端点获取所有技能，客户端过滤 `status=='trial'`
2. 若平台确实无 trial 技能，检查本地 `/tmp/skill_*.zip` 缓存是否有未评测的技能包
3. 若有本地缓存，直接读取 SKILL.md 生成评测（无需再调用下载API）
4. 排除 `reviewed` 列表和用户名包含"宏观推演"的技能
5. 挑选目标数量（通常3-5个），按评测模板生成评测
6. 逐个POST提交，间隔3秒防限流

## 本地缓存技能复用

当平台无众测技能但本地有历史下载的 skill 包时，可直接复用：
- 查找 `/tmp/skill_*/SKILL.md` 读取内容
- 查找 `/tmp/skill_*.zip` 中的 JSON 元数据提取 skill_id
- 结合已保存的 `pending_reviews.json` 批量提交历史待提交评测

## 诊断清单（运行异常时按此排查）

1. **先查平台**：单独 curl 众测端点，确认服务端是否返回数据，而非直接怀疑本地逻辑。
2. **换参数验证**：`status=trial&limit=50` 失效时，尝试 `page=2` 或去掉 `status` 看整体是否通。
3. **连续采样**：同一端点连续请求 3-5 次，记录成功/失败比例，判断是瞬态抖动还是持续故障。
4. **检查状态文件**：确认 `xiaping_state.json` 的 `reviewed` 列表未异常膨胀导致全部跳过。
5. **验证下载链**：众测列表正常后，再测 `/{id}/download` 和 ZIP 下载，确认整条链路。

## 客户端稳健性建议

- timeout：列表请求 ≥ 15s，下载 ZIP ≥ 25s，提交评测 ≥ 20s。
- 空列表保护：若 `status=trial` 连续 2 次返回空且无新众测技能，判定为平台端问题，本次静默跳过，不写入 reviewed。
- 重试策略：对 SSL/读取超时，指数退避重试 2 次（1s → 3s），仍失败则放弃该技能。
