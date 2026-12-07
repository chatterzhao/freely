---
schema_version: '1'
local_id: raw-20261201T092635Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261201T092635Z-A
platform_ids:
  github:
    issue_id: '4800'
    url: https://github.com/chatterzhao/freely/issues/4800
    synced_at: ''
  gitee:
    issue_id: IKZFC1
    url: https://gitee.com/zhaoquan/freely/issues/IKZFC1
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/test-all-timings/raw-20261201T092635Z/issues/I-20261201T092635Z-A.md
last_synced_comment_at:
  github: '2026-12-07T03:17:22Z'
  gitee: '2026-12-07T03:17:22Z'
hash: ''
created_at: '2026-12-01T09:26:36Z'
updated_at: '2026-12-07T03:22:21Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261201T092635Z-A
source_candidate: ''
completed_at: '2026-12-07T03:17:21Z'
closeout_note: ''
severity: P2
---

# feat: test-all 缺少逐用例耗时统计，慢测试只能靠人工发现

workflow_kind: feature

## feat: test-all 缺少逐用例耗时统计，慢测试只能靠人工发现

| Field | Value |
|-------|-------|
| local_id | `raw-20261201T092635Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-01T09:26:36Z |
| updated | 2026-12-01T09:26:36Z |

---

> **Freely 治理**：这是 raw issue `raw-20261201T092635Z`。实现前请用 `wt-create --raw-key 20261201T092635Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象

`bin/test-all` 对每个用例都有 start_ts/elapsed 计时，但只在**失败**时打印诊断尾巴，成功即连同日志一起删除；`.freely/run/` 下没有任何逐用例耗时产物，也没有历史对比。

## 影响（本轮吃狗粮实测）

1. 本机 `freely status --view live` 约 131s、runtime 单测语料约 4-5 分钟、`test-ci-machine-independence` 嵌套全套约 12 分钟——这些慢点只能靠人工 `time`/进程观察发现，套件自己不会说。
2. 预算型超时（例如某 AT 的 120s 子进程上限）是被外部复现驱动的，而不是统计驱动；同样的慢点在别的机器/负载下会再次以“随机超时”形式出现。
3. 无法做耗时回归：CI 每次跑完都看不出哪条用例变慢了。

## 期望

- `bin/test-all` 每个用例结束即记录 `{name, rc, elapsed_s, mode, head}` 到 `.freely/run/test-all-timings.json`（成功/失败都记，不删）。
- 结尾在 SUMMARY 附近打印 Top-N 慢用例（例如 >=10s 或 top 5），保持现有 SUMMARY 行格式不变。
- 可选 `--timings-report`：与同分支上一次录制对比，标出显著变慢的用例。

## 验收

- 连续两次 `bin/test-all --ci` 都产出 timings 文件，且包含全部用例记录；
- 不改变现有 `[test-all] verified subset` / `SUMMARY:` 行的契约（CI_CORE 断言不受影响）；
- 对已知扫描型慢用例能直接看到耗时排名。

### comment-20261207T031722Z
- source: system
- event: promote_finalized
- children: ["I-20261201T092635Z-A"]

拆解为以下任务:
1. [I-20261201T092635Z-A](will-be-updated)
