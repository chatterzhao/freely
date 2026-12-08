---
issue_id: I-20261104T080124Z-A
issue_path: docs/B2-docs/runtime/tauri-probe/raw-20261104T080124Z/issues/I-20261104T080124Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261104T080124Z-A
- issue_path: docs/B2-docs/runtime/tauri-probe/raw-20261104T080124Z/issues/I-20261104T080124Z-A.md
## Implementation Decision Note
- decision: 保留 Probe 为诊断/GUI 前身，PROJECT_INTENT 补定位，桥接契约单一 schema。
- why_this: 定位不清导致 Rust 投入无法评估，三份副本漂移。
- alternatives_considered: 删除 src-tauri（块过大且未定废弃）；保留三副本（继续漂移）。
- boundary_non_goals: 不重写 Rust/TS 运行时；不改宪法 §4 文本。
- residual_risk: TS/Rust 仍为引用式校验，未强制从 schema 生成。
