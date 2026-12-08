---
schema_version: '1'
local_id: raw-20261104T080124Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261104T080124Z-A
platform_ids:
  gitee:
    issue_id: IKSWBO
    url: https://gitee.com/zhaoquan/freely/issues/IKSWBO
    synced_at: ''
  github:
    issue_id: '4170'
    url: https://github.com/chatterzhao/freely/issues/4170
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/tauri-probe/raw-20261104T080124Z/issues/I-20261104T080124Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-11-04T08:01:25Z'
updated_at: '2026-12-08T22:50:44+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children:
- I-20261104T080124Z-A
source_candidate: ''
completed_at: '2026-12-08T15:00:00Z'
closeout_note: ''
---

# docs: 明确 Tauri Probe 的定位与演进路线

## 根因
`src-tauri/` 与前端 probe 的存在缺少清晰定位：是产品外壳、调试工具，还是未来 GUI 的基础？没有演进路线，导致 Rust 层投入产出无法评估。

## 证据
- `src-tauri/` 12 个 Rust 文件、`Cargo.toml` 存在，但宪法 §4 要求核心运行时用 Rust，而当前核心运行时仍是 Bash。
- `public/freely-probe-bridge-manifest.json`、`src-tauri/src/bridge_manifest.rs`、`src/frontend_probe_v0/bridgeManifest.ts` 三处维护桥接契约，仅 Rust 侧做单向校验。
- `PROJECT_INTENT.md` 定义 Freely GUI app 为可选 shell，但未说明 Probe 与 GUI 的关系。

## 影响
- 团队无法判断 Rust 层该继续投入还是冻结。
- 桥接契约三份副本，TS 侧无校验，漂移风险高。
- 与宪法 §4 的 Rust 要求混在一起，容易被误认为「Rust 已完成」。

## 修复方案
1. 明确 Probe 定位三选一：产品 GUI 前身 / 调试工具 / 实验废弃。
2. 若保留：给出演进路线（Probe 到 GUI 的最小里程碑），并把桥接契约收敛为单一 schema + 双向校验。
3. 若废弃：删除 `src-tauri/` 与前端 probe，宪法 §4 的 Rust 要求回到核心运行时本身，不与 UI 混淆。
4. 在 PROJECT_INTENT 中补一段「Probe 与 GUI、core 的关系」。

## 验收标准
- GREEN：PROJECT_INTENT 明确 Probe 定位与归属。
- GREEN：若保留，桥接契约只有一份 schema，TS/Rust 双向校验通过。
- GREEN：若废弃，`src-tauri/` 与 `src/frontend_probe_v0/` 删除且 CI 无残留引用。
- GREEN：宪法 §4 的 Rust 范围有明确解释，不再与 UI 混淆。
