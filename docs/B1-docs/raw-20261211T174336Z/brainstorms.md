---
b1_id: B1-20261211T174336Z
phase_state: completed
source_raw: raw-20261211T174336Z
source_url: https://github.com/chatterzhao/freely/issues/5527
produced_candidate: C-20261211T174336Z-A
created_at: 2026-12-12
---
# B1_IBM: 多 agent 并发下 pr-create 的 develop two-dot diff 误判反复阻塞
## 0. 设计意图审计（先于方案）
- 关键词族表: governance-merge-gate changed_paths_from_args:512 `git diff ... args.range`；pr-create-guarded gate 调 --range "$_gate_base..HEAD" :274-286；merge-base 回退 :517-527（仅 git 失败时）
- 三类分层: two-dot（当前，落后时反向-diff）；three-dot/merge-base（期望）；跳过 gate（禁止）
- 矛盾清单: git diff A..B 比的是两个 tree，B 落后 A 时上游编辑的文件反向显示为本分支改动 → "dropped 但含 code 文件"误判 → 反复 merge develop 重推 PR
- 二元决策：**继续**（单一 candidate C-20261211T174336Z-A）。证据：https://gitee.com/zhaoquan/freely/issues/IL297L 原文「把上游提交算成反向差异…需反复 merge develop 并重新推 PR」；证伪断言「normalize 到 merge-base(A,B)..B 后 gate 只看本分支提交」经 RED→GREEN 6 ok + cross-raw 9 ok 验证成立。
### 外部锚点
- raw-20261114T065554Z（同类 two-dot 坑）；raw-20261208T145938Z（gate baseline 同步）
- governance-merge-gate:512-527（two-dot + 条件 merge-base 回退）
- 判定: diff 判据错误（two-dot 反向）。影响面: governance-merge-gate（_normalize_range + main）。
### 0.1 全局适配反思（四问）
- Q1: 并发推进致 base 落后。Q2: 修复在 gate 内单一入口规范化，不改所有调用方。Q3: 与已有 merge-base 回退一致，无冲突。Q4: 门禁强度不变——仍 diff HEAD 改动，只是基准正确。
### 治理动作
- **继续**：C-20261211T174336Z-A → B2 → 测试 → pr-create。
