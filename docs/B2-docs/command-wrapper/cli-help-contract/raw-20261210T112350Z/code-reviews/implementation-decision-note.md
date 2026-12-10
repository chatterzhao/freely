---
issue_id: I-20261210T112350Z-A
issue_path: docs/B2-docs/command-wrapper/cli-help-contract/raw-20261210T112350Z/issues/I-20261210T112350Z-A.md
phase_state: completed
---

- issue_id: I-20261210T112350Z-A

## Implementation Decision Note

- decision: 只改顶层 usage 文本（`docs/system/workspace/scripts/runtime/freely:1106`），移除 `--project`、补 `--platform <github|gitee>`；新增 help-parity 测试。
- why_this: 实现脚本 `sync/raw-issue-pull` 的 usage() 与参数解析是参数集权威，且注释（57-59 行）明确「故意不支持 --project」以让 protected-branch 守卫落在当前工位。顶层 help 是错误一方，修文本即可，零运行时行为变更。
- alternatives_considered: (1) 在实现中加 --project 并改 caller_root 推导 —— 破坏「必须在包含 raw-key 的工位内执行」守卫，错误层次，否决；(2) 只在平台留评论 —— 未修复契约，dogfood 继续踩坑，否决。
- boundary_non_goals: 不改分派、不改参数解析、不改守卫、不改宪法/法律；只动一处帮助文本 + 一个测试文件。
- residual_risk: 顶层 usage 其它行可能有类似漂移；本轮仅修 raw-issue-pull，按独立 raw issue 分治，不做扩大化重构。
