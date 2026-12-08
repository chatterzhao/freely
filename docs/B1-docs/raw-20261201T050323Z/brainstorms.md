---
b1_id: B1-20261201T050323Z
phase_state: completed
source_raw: raw-20261201T050323Z
produced_candidate: C-20261201T050323Z-A
created_at: 2026-12-01
---
# B1_IBM: pretests-gate staged 路径 Windows 反斜杠误判
## 0. 设计意图审计
- 关键词族：derive_tasks_path → quality/pretests-gate:252；staged_paths git show → :路径；CROSS_PLATFORM_CONTRACT。
- 三类分层：当前实现（str(Path)）/ 历史局部（issue 报告）/ 权威（git 路径 POSIX）。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IKZ9GK ：Windows staged 模式误判 tasks 缺失，非 staged 通过。
- 外部锚点：issue 原文「git show :docs\...\tasks.md 读取失败」；git 索引路径恒为 `/`。
- 判定：bug（路径分隔符未规范化）。
## 0.1 四问
Q1 流程能力；Q2 gate 拥有路径判定；Q3 无反设计；Q4 判据从「本地文件存在」扩展到「git 索引路径可读」，不绕过门禁。
## Decision: derive_tasks_path 返回 as_posix()。
## Candidate
- candidate_id: C-20261201T050323Z-A
- status: promoted
- milestone: M-20261201T050323Z-A
