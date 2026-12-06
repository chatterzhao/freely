---
schema_version: '1'
local_id: raw-20261206T003924Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261206T003924Z-A
platform_ids:
  gitee:
    issue_id: IL0Q90
    url: https://gitee.com/zhaoquan/freely/issues/IL0Q90
    synced_at: ''
  github:
    issue_id: '4855'
    url: https://github.com/chatterzhao/freely/issues/4855
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-06T00:39:36Z'
updated_at: '2026-12-06T06:09:08Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261206T003924Z-A
source_candidate: ''
completed_at: '2026-12-06T05:45:00Z'
closeout_note: ''
severity: P1
---

# fix: wt-create 在做工认领后重试静默 rc=3

workflow_kind: fix

## fix: wt-create 在做工认领后重试静默 rc=3

| Field | Value |
|-------|-------|
| local_id | `raw-20261206T003924Z` |
| kind | `raw` |
| phase_state | `absorbed` |
| canonical | `none` |
| created | 2026-12-06T00:39:36Z |
| updated | 2026-12-06T05:35:00Z |

---

> **Freely 治理**：这是 raw issue `raw-20261206T003924Z`。实现前请用 `wt-create --raw-key 20261206T003924Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象
为新 raw 建工位时，首次 `wt-create` 已成功打上 `doing` 标签但在后续 scan 阶段被 SIGTERM 中断，工位未建成。释放 `doing` 前重试 `wt-create`，脚本只输出 `wt-create: 认领检查（平台 doing 标签）...` 后以 rc=3 退出，没有输出预期的“已被其他会话认领”提示块。

## 根因假设
`wt-create` 中 `claim-doing` 通过命令替换赋值；在 `set -euo pipefail` 下，rc=3 使赋值语句直接终止脚本，后续的 `if [[ $_claim_rc -eq 3 ]]` 友好提示分支不可达。

## 影响
- 本会话自己认领后重试（中断恢复场景）会被误判为“不可建工位”，且没有可操作提示。
- 与 084654Z doing 认领功能的“跨设备防撞”目标冲突：持有者本人无法安全重试。

## 验收标准
1. `claim-doing` rc=3 时必须打印 actionable 的“已被认领/请先 release-doing”提示，不应静默退出。
2. 中断恢复场景可识别本会话已认领并给出明确恢复命令。
3. 增加回归：模拟 claim-doing rc=3，断言 `wt-create` 输出提示块且退出码稳定。
4. 不得绕过 doing 认领门禁。

## Comments

### comment-2026-12-06T01:21:18Z-zhaoquan

#### resolution-20261206T061457Z
- status: adopted
- reason: 采纳评论建议的 `_claim_rc=0` + `|| _claim_rc=$?` 写法，使 rc=3/rc=1 分支可达；并按评论意见一并覆盖 rc=1（degraded 不阻塞）路径。实现见 6fcef6139，回归见 test-wt-create-claim-exit.py（rc=0/1/3 三分支）
- resolved_by: freely-agent


**确认：这个 rc=3 静默退出是真问题，我复现了。**

**定位**：`wt-create` 顶部 `set -euo pipefail`（L2），认领段 L421–423 是 `_claim_out="$(... platform-adapter.py claim-doing "$raw_key" 2>&1)"; _claim_rc=$?`。`set -e` 下这个纯赋值的退出码就是命令替换的退出码，`claim-doing` 返回 3 时赋值语句本身失败 → 在到达 `if [[ $_claim_rc -eq 3 ]]` 之前就退出（rc=3），友好提示块不可达。最小复现：`bash -c 'set -euo pipefail; x="$(bash -c "exit 3")"; rc=$?; echo reached'` → 无任何输出、退出码 3。

**影响比正文更大**：`claim-doing` 在平台不可读/degraded（非 acquired 也非 claimed）时返回 **1**，同样被 `set -e` 干掉 → `else` 的“记 sync-debt、不阻塞建工位”分支也是死代码。一次临时读失败会把 wt-create 以 rc=1 中止且无提示，和“读失败不阻塞”的设计意图正面冲突。建议一并修，不要只修 rc=3。

**测试缺口**：`test-wt-create-doing-claim.py` 只对 Python 侧 `claim_doing()` 用 FakeHandler 做单测，完全没有覆盖 shell 的 rc 传播，所以这个 bug 漏过去了（正是验收第 3 条要补的）。

**修复建议**（已验证 rc=1 / rc=3 都能正确进入对应分支）：

```bash
_claim_rc=0
_claim_out="$(... claim-doing "$raw_key" 2>&1)" || _claim_rc=$?
```

要点：`||` 让该赋值不在 `set -e` 触发范围内；先初始化 `_claim_rc` 免得 `set -u` 下未赋值报 unbound。

**关于验收第 2 条（中断恢复识别“本会话已认领”）**：纯 `doing` label 分不清“我上一次中断的残留”还是“别人”，所以“识别本会话已认领”其实做不到。务实做法是在失败提示里明确给恢复命令 `platform-adapter.py release-doing <raw_key>`（或 `wt-close`），让持有者先摘掉自己残留的 doing 再重试；若真要区分 self/other，就得记录“谁在 doing”（如 `doing/<device>` 或认领 comment），那会偏离当前极简 label 方案。
