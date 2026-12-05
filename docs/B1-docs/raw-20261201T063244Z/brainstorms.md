---
b1_id: B1-20261201T063244Z
phase_state: completed
source_raw: raw-20261201T063244Z
source_url: https://gitee.com/zhaoquan/freely/issues/IKZAKW
produced_candidate: ""
created_at: 2026-12-05
---

# B1_IBM: GitHub 冷探针 10s 超时误判平台不可用

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - 机制名: `_retry_read` / `_probe_handler` / `detect_reason` → `docs/system/workspace/scripts/sync/platform-adapter.py`
  - 症状名: `gh timed out after 10s` / `handler unavailable` → 同上 + `docs/system/workspace/scripts/tests/`
  - 治理名: `platform_closed` / `absorbed` / `dropped` / `closeout_note` → `docs/LAWS.md §2C` + `docs/system/workspace/scripts/lifecycle/raw_metadata_contract.py`
  - 历史 raw key: `raw-20261103T132526Z` / `raw-20261102T130603Z` → `git log`
- 怀疑多份文档: 是——当前实现（platform-adapter.py）、历史局部（B2-docs/platform/adapter-rest-fallback）、权威恢复点（LAWS §2C）
- 三类分层表:
  - 当前生效实现: `docs/system/workspace/scripts/sync/platform-adapter.py`（权重：现状）
  - 历史局部文档: `docs/B2-docs/platform/adapter-rest-fallback/raw-20261201T093053Z/`（权重：仅背景）
  - 当前权威恢复点: `docs/LAWS.md §2C` + `raw_metadata_contract.py`（权重：当前真相）
- 矛盾清单: 无——实现、测试、契约三者一致，未发现冲突文档
- 二元决策: **dropped（附覆盖者证据，见下）**

### 外部锚点（引用原文，≥2 类）
- 既有实现: `platform-adapter.py:224` `value, _error = _retry_read(_do_probe)` —— `_probe_handler` 已用重试包裹探测；`platform-adapter.py:1224-1226` `_READ_ATTEMPTS=3`、`_READ_BACKOFF=(0.5,1.5)`、`_TERMINAL_MARKERS=("authentication","bad credentials","401 unauthorized","not found","404")`（不含 timeout → 超时可重试）
- 既有验收测试: `tests/test-platform-handler-probe.py::test_probe_retries_transient_failure` —— 「FakeHandler([False,True]) → handler 解析成功、calls==2」，即"第一次失败、第二次成功 → available"
- 引入提交: `75fc317c5 fix: platform write channel reports failures…(raw-20261103T132526Z)` + `880777fad fix: cache/retry platform handler probe…(raw-20261102T130603Z)`

### 判定（五选一）
- **诉求已被实现覆盖（dropped）**：
  - 修复建议①（timeout 经 `_retry_read` 重试至少一次再定性）→ 已实现（`_probe_handler` wrap + `_READ_ATTEMPTS=3`，失败不缓存）
  - 修复建议②（报告文本区分 timeout / 未认证 / 未安装 / 无权限）→ 已实现（`GitHubHandler.detect_reason` 分支）
  - 修复建议③（补测试：第一次超时、第二次成功 → available）→ 已实现（`test_probe_retries_transient_failure`）

### 与既有断言的冲突
- 无。

### 影响面
- 无需改代码；仅需把该 raw issue 收敛为 `dropped` 并留本地记录（本文件 + 元数据）。

## 0.1 全局适配反思（四问）
- Q1 类别: 治理元数据修复（issue 处置）
- Q2 职责边界: 与 `raw_metadata_contract`（终态校验）共享；最终判定归 B1 §0
- Q3 结构性冲突: 无——除本工位文档外不需额外实现
- Q4 门禁失配: 无——dropped 终态与门禁维度（phase_state）一致

## Input
- 来源: Gitee `IKZAKW`（平台 open issue），raw-20261201T063244Z

## Problem
GitHub 冷探针 10s 超时误判平台不可用（详见 issue.md 的现象 / 根因 / 修复建议）。

## Decision
**dropped** —— 诉求已被现 develop 实现覆盖（`_retry_read` 重试 + `detect_reason` 分支 + `test_probe_retries_transient_failure`），无需再实现。原 issue 的观察很可能是基于更旧打包版、或在"每次重试都 >10s"的极端冷启动下偶发（issue 自己也写了"第二次约 3.9s 成功"，说明重试能兜住）。

## 覆盖者证据
- `platform-adapter.py:224` `_retry_read(_do_probe)`（commit `75fc317c5` / raw-20261103T132526Z）
- `platform-adapter.py:1224-1226` `_READ_ATTEMPTS=3` + `_TERMINAL_MARKERS`（timeout 属可重试、失败不缓存）
- `GitHubHandler.detect_reason` 分支（timeout / auth / not-installed / no-access 区分）
- `tests/test-platform-handler-probe.py::test_probe_retries_transient_failure`（commit `880777fad` / raw-20261102T130603Z）

## 下一跳
- 标记 raw `phase_state=dropped`（completed_at + closeout_note=本文证据）
- 提交本 brainstorms.md → pr-create → merge 持久化（工位删除后记录不丢）
- `freely comment` 覆盖证据到双平台；关闭平台 issue