# PRD: gitee close failure actionable diagnosis
- issue_id: I-20261212T054514Z-A
## Goal
gitee primary 仓库 close 副本失败时，错误信息可操作：保留 HTTP 404、区分不存在/已关闭、给出 list --state '' 排查命令。
## 实现方案
1. platform-adapter.py 新增 gitee_close_guidance(issue_number, error)：含 list --state '' --per-page 100 + get + 两种分支说明（单例源）。
2. GiteeHandler.close_issue 失败保留 r.stderr（HTTP 404）于 error，附加 guidance 字段；成功路径不变。
3. raw_lifecycle_effects._report_platform_statuses 打印 guidance 行。
4. 测试 test-gitee-close-guidance.py 11 ok + 真实 close IL28LJ 端到端。
## Dev-Loop Handoff
- 改动：platform-adapter.py / raw_lifecycle_effects.py / 新测试
- RED→GREEN：旧实现 error 为空 → 11 ok + 端到端 HTTP 404+引导
- 边界：不改 fail-closed；不读 token
