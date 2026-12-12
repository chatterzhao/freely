---
b1_id: B1-20261211T141643Z
phase_state: completed
source_raw: raw-20261211T141643Z
source_url: https://github.com/chatterzhao/freely/issues/5395
produced_candidate: C-20261211T141643Z-A
created_at: 2026-12-12
---
# B1_IBM: review 结论无分岔出口（继续改 / 放弃关闭）
## 0. 设计意图审计（先于方案）
- 关键词族表: verdict VALID → review_verdict.py:26 (pass/fail/needs_changes)；pass-only 门禁 → review-verdict.sh:38-70；never-merged 强退 → wt-close:1001-1022；归档 ref → wt-close:940-964
- 三类分层: 词汇表三态（fail/needs_changes 门禁等价）；放弃收口无命令；close-pr 仅在合并后调用（141830Z 已补 adapter 能力，但放弃路径未用）
- 矛盾清单: 判定"方向错"只能人工 force discard，未合并 tip 不可恢复；PR 长期 open
- 二元决策：**继续**（单一 candidate C-20261211T141643Z-A）。证据：https://gitee.com/zhaoquan/freely/issues/IL28LJ 原文「没有任何命令能关闭平台 PR、标记 dropped、或安全处置未合并的提交」；证伪断言「放弃可分岔为命令驱动且归档保底，不放宽 pass-only 合并门禁」经 test-verdict-contract（727 文档全解析）+ 新测试 11 ok 验证成立。
### 外部锚点
- review_verdict.py:26 三态；review-verdict.sh 只 pass 放行
- raw-20261211T141830Z（adapter close-pr 能力，已合并，本 raw 复用）
- raw-20261211T141535Z（非 pass verdict 留痕，姊妹 raw）
- 判定: 能力缺口（放弃路径）。影响面: review_verdict.py(pr-abandon.py/新命令) + review_verdict.py(+dropped) + runtime dispatch。
### 0.1 全局适配反思（四问）
- Q1: 放弃方向无出口。Q2: 复用 adapter close-pr，不新增第二套平台写。Q3: 无冲突。Q4: 不放宽门禁——dropped 不授权合并，仍只 pass 放行。
### 治理动作
- **继续**：C-20261211T141643Z-A → B2 → 测试 → pr-create。
