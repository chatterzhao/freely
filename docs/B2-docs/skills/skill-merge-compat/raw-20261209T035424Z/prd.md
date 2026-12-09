# PRD: availability-manager SKILL.md references 断链修复

- issue_id: I-20261209T035424Z-A
- milestone: M-20261209T035424Z-A

## Goal
修复 SKILL.md 4 处 references 断链，使所有引用可解析，并补引用完整性测试防止回归。

## 实现方案
替换 SKILL.md 第 179-182 / 201-204 行旧名引用为 references/merged-*.md；新增 tests/unit/test-skill-reference-integrity.py，遍历 SKILL.md 全部相对链接断言文件存在且旧名零命中。

## Dev-Loop Handoff
- phase_state: done_b2_ibm → in_dev
- 先跑 RED（断链必失败）→ 改 SKILL.md → GREEN 全绿 → test-pre-merge 验证 → PR → merge → wt-close
- pre_tests: verification/pre-tests.md
