---
issue_id: I-20261207T095011Z-A
issue_path: docs/B2-docs/platform/windows-test-lane/raw-20261207T095011Z/issues/I-20261207T095011Z-A.md
phase_state: in_dev
---

- issue_id: I-20261207T095011Z-A
- issue_path: docs/B2-docs/platform/windows-test-lane/raw-20261207T095011Z/issues/I-20261207T095011Z-A.md

## Implementation Decision Note

- decision: 19 个测试文件 23 处裸 bash 统一改为 windows_test_support 全路径调用；新增源码守卫进 CORE/CI_CORE。
- why_this: Windows CreateProcess 先查 System32，PATH 前置无效；显式全路径是唯一结构性修复。
- alternatives_considered: PATH 前置（实测无效）、只修失败测试（23 处散落不可持续）。
- boundary_non_goals: 不改产品运行时代码；不降低断言；不引入新测试框架。
- residual_risk: 守卫只覆盖 tests/ 下 .py，未来若新增 shell 脚本裸调用需另行约束。
