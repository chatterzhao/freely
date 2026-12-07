# Tasks: I-20261204T130216Z-A

- issue_id: I-20261204T130216Z-A
- issue_path: docs/B2-docs/runtime/runtime-start-stop-lifecycle-and-process-leak-governance/raw-20261204T130216Z/issues/I-20261204T130216Z-A.md

## S1 测试先行（RED）
- [ ] T1 编写 `docs/system/workspace/scripts/tests/test-freely-runtime-unbound-locals`（--case recovered / --case stop-candidates）
- [ ] T2 在当前代码上运行，确认 AT-001/AT-002 RED（输出 unbound variable）
- [ ] T3 在 `verification/test-evidence/acceptance-1.log` / `acceptance-2.log` 记录 RED 证据

## S2 最小实现
- [ ] T4 `manager_runtime_recover_workers_if_needed` 的 `recovered` 在 `local` 声明处初始化为 0
- [ ] T5 `stop_project_runtime` 的 `watchdog_candidates` / `dispatcher_candidates` / `supervisor_candidates` 在 `local` 声明处初始化为空串
- [ ] T6 核对未改变 strict mode、pid 归属校验、去重与返回契约

## S3 GREEN + 回归
- [ ] T7 运行 AT-001..003 全绿并记录 GREEN 证据
- [ ] T8 既有 daemon / recovery 测试不回归

## S4 真实 CLI 证据
- [ ] T9 隔离 fixture 上执行真实 `freely daemon stop` / `daemon status`，记录 AT-004/AT-005 live artifact
- [ ] T10 更新 pre-tests.md 的 red-green-status / status / evidence_file

## S5 Guarded closeout
- [ ] T11 `freely pr-create-guarded` → `freely pr-review-guarded` → `freely pr-merge-guarded develop <branch>`
- [ ] T12 `freely wt-close --raw-key 20261204T130216Z`
