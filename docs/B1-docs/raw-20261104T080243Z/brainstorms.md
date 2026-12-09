---
b1_id: B1-20261104T080243Z
phase_state: completed
source_raw: raw-20261104T080243Z
produced_candidate: C-20261104T080243Z-A
created_at: 2026-11-04
---
# B1_IBM: 命令用法 7 面统一
## 0. 设计意图审计
- 关键词族：feedback --repo / wt-create --kind / wt-close <branch> → usage_check.py；manifest 真源 → command_manifest.py。
- 三类分层：当前实现（manifest 已落地，7 面仍有矛盾）/ 历史局部（各脚本 usage）/ 权威（manifest + 检查器）。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IKSWCG ：7 面互相矛盾，agent 按旧文档执行即失败。
- 外部锚点：issue 原文「feedback --repo 已不支持但文档仍写」；checker 实测 6 处命中。
- 判定：实现未完成（文档漂移未清理、无一致性检查）。
## 0.1 四问
Q1 流程能力；Q2 manifest 拥有命令真源，checker 拥有文档一致性；Q3 无反设计；Q4 不绕过门禁，新增可检测维度。
## Decision: 清理 6 处已知矛盾 + 提供 freely docs check-usage 基线检查。
## Candidate
- candidate_id: C-20261104T080243Z-A
- status: promoted
- milestone: M-20261104T080243Z-A
