---
schema_version: '1'
local_id: raw-20261206T055410Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261206T055410Z-A
platform_ids:
  github:
    issue_id: '4857'
    url: https://github.com/chatterzhao/freely/issues/4857
    synced_at: ''
  gitee:
    issue_id: IL0RM6
    url: https://gitee.com/zhaoquan/freely/issues/IL0RM6
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/gate/test-performance/raw-20261206T055410Z/issues/I-20261206T055410Z-A.md
last_synced_comment_at:
  github: '2026-12-06T09:25:21Z'
  gitee: '2026-12-06T09:25:21Z'
hash: ''
created_at: '2026-12-06T05:54:15Z'
updated_at: '2026-12-06T09:33:09Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261206T055410Z-A
source_candidate: ''
completed_at: '2026-12-06T09:24:10Z'
closeout_note: ''
severity: P2
---

# perf: runtime-tdd-evidence 的 RED probe 全跑 44 个测试导致慢环境超时

workflow_kind: fix

## perf: runtime-tdd-evidence 的 RED probe 全跑 44 个测试导致慢环境超时

| Field | Value |
|-------|-------|
| local_id | `raw-20261206T055410Z` |
| kind | `raw` |
| phase_state | `absorbed` |
| canonical | `docs/B2-docs/gate/test-performance/raw-20261206T055410Z/issues/I-20261206T055410Z-A.md` |
| created | 2026-12-06T05:54:15Z |
| updated | 2026-12-06T09:33:09Z |

---

> **Freely 治理**：这是 raw issue `raw-20261206T055410Z`。实现前请用 `wt-create --raw-key 20261206T055410Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象

`docs/system/workspace/scripts/tests/test-runtime-tdd-evidence.py` 的 `runner_checks()` 中，RED probe 步骤（第 141-153 行）为了验证「unit runner 能检测到故意失败的测试」，做了两件事：

1. `shutil.copytree(UNIT_DIR, probe_dir)` 复制**整个 unit 目录**（当前 43 个测试）到临时目录；
2. 加入一个故意失败的 `t-zz-probe.sh` 后，调用 `bash <probe_dir>/run.sh` —— **无 filter，跑全部 44 个测试**。

`run.sh` 的调用带 `timeout=600`。在本机（Windows/MSYS，python 冷启动 5-40s 波动）这轮稳定超过 600s，抛 `subprocess.TimeoutExpired`，导致 `test-runtime-tdd-evidence.py` 失败、进而使整个 `bin/test-all --ci` 无法取得绿证据。今天是连续 3 次全量重跑（合计约 2.5 小时）都卡在这一步。

## 根因

验证目标与实际代价不匹配：

- 断言只需要证明「runner 在有一个测试故意失败时会返回非 0 且输出包含该失败标记」（第 152-153 行）。
- 但实现却重跑了整个 unit 套件（44 个测试 × 每个单独 bash 进程 + python 冷启动）。
- `run.sh` 本身支持 `bash run.sh <prefix>` 只跑匹配前缀的测试（第 16-39 行、Usage 第 10 行），却被忽略。

## 已验证的可行改进（语义等价、强度不降）

实测把 RED probe 调用改为 `bash <probe_dir>/run.sh zz-probe`：

- 只跑 1 个测试，本地 0.1 秒完成；
- 输出 `=== t-zz-probe.sh` / `[FAIL] probe fails on purpose` / `=== unit: 1 file(s), 1 ok, 1 failed`；
- 返回 rc=1，完全满足第 152-153 行的两个断言。

这是更精确的验证：只针对「runner 能变红」这一行为，不再被无关测试的稳定性/耗时干扰。断言数量、失败信号、fail-closed 语义均不变。

注意 `run.sh` 的 filter 目前只保存最后一个参数（`--list` 与前缀不能同时传）；若 probe 改用 filter，无需 `--list`，不受影响。是否顺手修 filter 组合由工位评估。

## 影响面

- 任何在慢环境（Windows/MSYS、CI 冷启动、低配 runner）跑 `bin/test-all --ci` 的工位都被这单点拖垮；纯元数据改动也要为这一轮付完整 unit 套件代价。
- 今天是 142407Z 的 PR 收口被此阻塞（最终 HEAD 9b80f0669 无法取得绑定证据，未合并）。
- 不是功能回归：三个超时测试单独跑均 43s 绿，代码本身无问题。

## 是否已有 raw 覆盖

- `raw-20261202T125040Z`（perf: 全量 test-gate 与 pr 门禁耗时过长）现象里提到「test-runtime-tdd-evidence 内跑两轮 unit 套件」，其修复把第一轮 GREEN corpus 改为 `run_cached.sh`（见该文件第 44-47 行注释）。
- 但**第二轮 RED probe 仍原样保留、故意绕缓存全跑 44 个测试**，且该 raw 已 absorbed/completed/closed。
- 因此「RED probe 应用 filter 缩到 1 个测试」这个具体缺陷未被已实现内容覆盖，属于同一性能主题下的新切入点。若评审认为应复活 125040Z 而非新建，请在 raw 上说明并重开；按 §1 决策树我倾向新建独立 raw 以便单独验收。

## 验收标准

1. `test-runtime-tdd-evidence.py` 的 RED probe 不再执行完整 unit 套件；在慢环境单文件内可在秒级完成。
2. 「unit runner 能检测故意失败测试」的断言仍存在且强断言（rc≠0 + 输出含失败标记），不删、不弱化。
3. `bin/test-all --ci` 的 CI_CORE 名单与判据不变；不通过放宽 timeout、缓存 RED probe、或跳过断言来「变绿」。
4. 提供 RED/GREEN 证据：旧设计在慢环境超时（已有今日 3 次全量日志），新设计绿且断言仍在。
5. 证据绑定最终 HEAD，经独立评审后按 guarded PR 合并。

### comment-20261206T092449Z
- source: system
- event: promote_finalized
- children: ["I-20261206T055410Z-A"]

拆解为以下任务:
1. [I-20261206T055410Z-A](will-be-updated)
