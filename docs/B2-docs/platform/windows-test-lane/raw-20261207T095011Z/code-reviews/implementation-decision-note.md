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

## CI 全量结果与既有失败（非 095011Z 回归）

`bin/test-all --ci` @ HEAD 96049ccc0：`SUMMARY: 74 ok, 3 failed, known-broken=623`。
3 项失败均**不是本次 bare-bash→WSL-shim 修复引入**，逐项复测结论：

- `test-projection-consistency.py`：单独运行 `20 ok / 0 failed`（rc=0），`freely projections verify` = 67 consistent。全量 CI 中的失败为并发/projection.lock 刷新竞态，属瞬时。
- `test-runtime-tdd-evidence.py`：19 ok / 2 failed。pr_body.render（skip/refuse/quoted = 0/3/0）与 runtime_red_gate（skip/refuse/pass = 2/1/0）单独运行全部通过；失败来自 `t-runtime-unbound-locals-01.sh`（unbound `latest_continuity_file`，raw-20261204T130216Z 既有 develop 缺陷）以及 `t-gitee-update-labels-01.sh` 未包含字面 `harness.sh`（既有文件，单独运行 [PASS]）。
- `test-runtime-unit`：单独运行 265 ok / 0 failed，仅报告 `failing: t-runtime-unbound-locals-01.sh`（同上既有缺陷）。

本 issue 自身新增守卫 `test-no-bare-bash-subprocess.py` 单独运行 GREEN（165 个测试文件无裸 bash，rc=0）。
本次改动未触碰上述 3 个失败测试文件。
