---
b1_id: B1-20261104T080251Z
phase_state: completed
source_raw: raw-20261104T080251Z
produced_candidate: C-20261104T080251Z-A
created_at: 2026-11-04
---
# B1_IBM: 命令 manifest 与副作用声明
## 0. 设计意图审计
- 关键词族：bin/ 入口 → command_manifest.py；副作用事故 → pr-merge-guarded _sync_issues_changed_in_merge；contracts/ 目录。
- 三类分层：当前实现（86+ 入口无 manifest）/ 历史局部（usage() 内嵌）/ 权威（机器可读契约 + 覆盖率）。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IKSWCH ：docs-only 合并误关 13 个无关 issue。
- 外部锚点：issue 原文「一次 docs-only 合并误关 13 个无关 open issue」；contracts/ 现有目录。
- 判定：实现未完成（副作用边界未声明）。
## 0.1 四问
Q1 流程能力；Q2 与 commands.md/usage 共享契约，manifest 为机器真源；Q3 无反设计；Q4 不绕过门禁，新增可审计维度。
## Decision: 为每个 bin 入口生成 manifest，提供 freely commands --json/--coverage；区分 manifest 覆盖与 audited 覆盖，避免空文本假 100%。
## Candidate
- candidate_id: C-20261104T080251Z-A
- status: promoted
- milestone: M-20261104T080251Z-A
