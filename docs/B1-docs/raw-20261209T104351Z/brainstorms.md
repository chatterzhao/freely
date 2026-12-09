---
b1_id: B1-20261209T104351Z
phase_state: completed
source_raw: raw-20261209T104351Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1P0B
produced_candidate: C-20261209T104351Z-A
created_at: 2026-12-09
---

# B1_IBM: scan 平台 issue 只按标题区分 [RAW-*]/[I-*]

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜
- 关键词族：`extract_raw_key` / `platform_issue_raw_key` / `_build_raw_key_index` / `[RAW-]` / `[I-]` → `docs/system/workspace/scripts/runtime/task-lifecycle-scan.py`。
- 怀疑多份文档：raw 提取逻辑至少在 `platform-adapter.extract_raw_key`（分支用）与本文件同名函数（issue 用）各一份。
- 三类分层：当前生效实现 = `task-lifecycle-scan.py:381 extract_raw_key` + 3 处 `title+body` 调用（L810/L828/L1072）；历史局部 = `_build_raw_key_index` 已 title-only；权威点 = `is_identity_title`（platform-adapter）区分 `[RAW|I]-` 前缀。
- 矛盾清单：`extract_raw_key` docstring 称「title + body」，而 `[I-*]` 正文含 `promoted_from: raw-...` 会被当 raw key；`_build_raw_key_index` 仅 title-only 未显式排除 `[I-*]`。
- 二元决策：**继续**。方向：平台 issue 归 raw 只读标题，按 `[RAW-*]`→raw、`[I-*]`→linked(None) 前缀判定，无前缀做 title-only raw-* 回退。

### 外部锚点
- 既有实现：`platform-adapter.is_identity_title`「`^\[(?:RAW|I)-<key>(-[A-Z])?\]`」——证明标题前缀是身份真源。
- 既有测试：`test-scan-platform-adapter-import.py` 要求 scan 使用 platform-adapter 符号。
- 现状：L810/828/1072 `extract_raw_key(title + "\n" + body)`。

- 判定：**实现偏差**（body 参与身份判定）。
- 冲突：无。影响面：`task-lifecycle-scan.py` + 新增测试。

## 0.1 全局适配反思
- Q1 类别：治理元数据修复。
- Q2 职责：平台 issue→raw 关联；身份真源为标题前缀。
- Q3 无结构性冲突。
- Q4 门禁测存在性，本轮修正身份判据维度。

## Input
- raw-20261209T104351Z（IL1P0B），P2。`[I-*]` 平台 issue 被 body 里的 raw 引用误绑为 raw 副本。

## Problem
`extract_raw_key(title+body)` 使 `[I-*]`（B2 产物，正文含 `promoted_from: raw-...`）被识别为某 raw 的 key → 错绑。

## Decision
新增 `platform_issue_raw_key(title)`：`[RAW-<key>]`→key；`[I-...]`→None；无前缀→title-only `raw-*` 回退。把 3 处 `title+body` 调用与 `_build_raw_key_index` 统一改用该函数。不回退扫 body。

## Candidate
- C-20261209T104351Z-A（promoted，M-20261209T104351Z-A）
