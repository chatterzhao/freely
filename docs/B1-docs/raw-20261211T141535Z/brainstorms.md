---
b1_id: B1-20261211T141535Z
phase_state: completed
source_raw: raw-20261211T141535Z
source_url: https://github.com/chatterzhao/freely/issues/5387
produced_candidate: C-20261211T141535Z-A
created_at: 2026-12-11
---
# B1_IBM: review 非 pass 结论不留痕
## 0. 设计意图审计（先于方案）
- 关键词族表: pr-review-guarded review_file 写入 → :704（仅 pass 分支）；manual_required → :810；FAILED → :828；review-verdict.sh 只接受 pass
- 三类分层: pass 分支写 review 文档+commit；非 pass 分支只 echo+exit 1；合并门禁只能看有无 pass 文档
- 矛盾清单: "没审"与"审了不通过"在门禁上同形；跨设备接手不可见
- 二元决策：**继续**（单一 candidate C-20261211T141535Z-A）。证据：https://gitee.com/zhaoquan/freely/issues/IL28KH 原文「fail/needs_changes/manual_required 三条路径都不留任何可机读记录」；证伪断言「非 pass 结论可写文档且不破坏 pass-only 合并门禁」经 review-verdict.sh 只接受字面 pass 验证成立。
### 外部锚点
- pr-review-guarded:704（pass 分支写文档）；:810/:828（非 pass 只打印）
- review-verdict.sh（只字面 pass 返回 0，#4150）
- raw-20261211T104942Z（verdict 新鲜度，本 raw 不做）
- 判定: 实现缺口（traceability）。影响面: pr-review-guarded + 新测试。
### 0.1 全局适配反思（四问）
- Q1: review 结论留痕。Q2: 写入仍在 pr-review-guarded 内。Q3: 无冲突。Q4: 不放宽门禁（非 pass verdict 仍拒合并）。
### 治理动作
- **继续**：C-20261211T141535Z-A → B2 → 测试 → pr-create。
