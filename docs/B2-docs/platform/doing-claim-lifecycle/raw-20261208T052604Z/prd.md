# PRD: wt-claim-decision 退出码契约补齐

- issue_id: I-20261208T052604Z-A
- raw: raw-20261208T052604Z (GitHub #4999 / Gitee IL19GU)
- epic/story: platform / doing-claim-lifecycle

## Goal

`wt_claim_decision` 的所有 return 路径都返回 `(dict, int)` 二元组，与函数声明和 docstring 一致；`wt-claim-decision` CLI 在 resume/acquired/degraded 下输出合法 JSON 并返回正确退出码，消除 `ValueError: too many values to unpack`。

## 实现方案

1. `docs/system/workspace/scripts/sync/platform-adapter.py`：
   - resume 分支 → `return {...}, 0`
   - acquired 分支 → `return {...}, 0`
   - degraded 分支 → `return {...}, 1`
   - 其余 holders/local_owned/claimed 三条 `, 3` 不变。
2. 新增 `docs/system/workspace/scripts/tests/test-wt-claim-decision-exit-code.py`：
   - 载入 platform-adapter 模块，stub `doing_status` + `claim_doing`，分别命中 resume/acquired/degraded；
   - 断言返回值是 `(dict, int)` 二元组、dict 的 decision 正确、退出码正确。
3. 将测试登记进 `bin/test-all` 的 CORE 与 CI_CORE。

## Dev-Loop Handoff

- 文件：`docs/system/workspace/scripts/sync/platform-adapter.py`、`docs/system/workspace/scripts/tests/test-wt-claim-decision-exit-code.py`、`bin/test-all`。
- RED：先写测试，当前实现下 resume/acquired/degraded 返回单 dict → 断言 `isinstance(r, tuple) and len(r)==2` 失败。
- GREEN：补退出码后测试全绿。
- 不改契约语义、不加 waiver。