---
b1_id: B1-20261212T055405Z
phase_state: completed
source_raw: raw-20261212T055405Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL2AUD
produced_candidate: C-20261212T055405Z-A
created_at: 2026-12-12
---
# B1_IBM: pr-review-guarded 非 pass 分支 helper 定义在调用之后
## 0. 设计意图审计
- 关键词族表: _write_nonpass_review_doc 调用 → pr-review-guarded:846/878（修复前），定义 → :887；bash 函数调用顺序语义
- 三类分层: pass 分支（正常）；manual_required/fail 分支（调用未定义的 helper → command not found）；修复（定义前置）
- 矛盾清单: ACP bridge 不可用 → 回退人工审查 → 必走 manual_required 分支 → 脚本崩溃；当前环境常见路径
- 二元决策：**继续**（单一 candidate C-20261212T055405Z-A）。证据：https://gitee.com/zhaoquan/freely/issues/IL2AUD 原文含 `line 846: _write_nonpass_review_doc: command not found`；证伪断言「helper 定义前置后两分支可用且不破坏 pass-only 门禁」经 test-review-nonpass-helper-order 7 ok（静态顺序+动态调用+文档生成）验证成立。
### 外部锚点
- raw-20261211T141535Z（引入 helper 但放错位置）
- 判定: 实现顺序 bug。影响面: pr-review-guarded（helper 定义位置）+ 新测试。
### 0.1 全局适配反思
- Q1: 回退路径崩溃。Q2: 仅移动现有函数。Q3: 无冲突。Q4: 门禁语义不变。
### 治理动作
- **继续**：C-20261212T055405Z-A → B2 → 测试 → pr-create → pr-merge（config stop_after=full）。
