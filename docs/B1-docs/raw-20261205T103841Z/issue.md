---
schema_version: '1'
local_id: raw-20261205T103841Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261205T103841Z-A
platform_ids:
  github:
    issue_id: '4846'
    url: https://github.com/chatterzhao/freely/issues/4846
    synced_at: ''
  gitee:
    issue_id: IL0OHT
    url: https://gitee.com/zhaoquan/freely/issues/IL0OHT
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/unit-cache-env-fingerprint/raw-20261205T103841Z/issues/I-20261205T103841Z-A.md
last_synced_comment_at:
  github: '2026-12-06T16:56:31Z'
  gitee: '2026-12-06T16:56:31Z'
hash: ''
created_at: '2026-12-05T10:38:42Z'
updated_at: '2026-12-06T17:01:08Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261205T103841Z-A
source_candidate: ''
completed_at: '2026-12-06T16:56:30Z'
closeout_note: ''
severity: P1
---

# fix: unit 缓存指纹缺少 Python 解释器/PATH，坏环境失败结果会被重放

workflow_kind: fix

## fix: unit 缓存指纹缺少 Python 解释器/PATH，坏环境失败结果会被重放

| Field | Value |
|-------|-------|
| local_id | `raw-20261205T103841Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-05T10:38:42Z |
| updated | 2026-12-05T10:38:42Z |

---

> **Freely 治理**：这是 raw issue `raw-20261205T103841Z`。实现前请用 `wt-create --raw-key 20261205T103841Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象

`docs/system/workspace/scripts/tests/unit/run_cached.sh` 的指纹只含 cache 版本、args、OS/uname、PYTHONUTF8/PYTHONIOENCODING/TMPDIR、语料与 runtime 文件哈希，不含 `PATH` / python3 实际解释器。于是在「python3 无 pyyaml 或 MSYS 大环境」下产生的失败 stdout+rc 会被写入缓存；切换到正确解释器或干净环境后，同一 KEY 继续重放失败，`bin/test-all --ci` 无法恢复绿色，除非删缓存。

## 复现

1. 用无 pyyaml 的 `python3` 跑 `bin/test-all --ci`，`test-runtime-unit` 因 `t-linked-close-01.sh` 失败。
2. 换到有 pyyaml 的 python3（或去掉超大环境变量）后重跑，仍从 `.freely/run/unit-cache/<key>` 重放同一份失败结果。
3. 删除 `.freely/run/unit-cache` 后，同一套语料 43 文件全绿。

## 根因

缓存键把「环境指纹」缩成了四个变量，未覆盖决定子进程行为的解释器与 PATH；这与 raw-20261202T125040Z 的「内容哈希 + 依赖指纹 + 环境」承诺不一致。缓存仍然逐字节重放 stdout+rc，消费者仍做完整断言，因此问题不是断言放宽，而是**缓存把过时失败当成事实**。

## 修复方向

指纹加入 `command -v python3` 的真实路径（或 `python3 -c "import sys; print(sys.executable)"`）、`PATH` 的规范化哈希，以及影响 MSYS exec 的超大环境变量长度摘要；保留 NO_CACHE 旁路。补一条回归：同一 KEY 下改变 python3 解释器必须 miss。

## 验收

- 切换 python3 解释器后 unit 缓存 miss，重新执行并得到真实结果。
- 不改变语料时，稳定环境下仍命中缓存且消费者断言不减。
- 全量 `bin/test-all --ci` 在干净环境绿；不删断言、不跳过 CI_CORE。

### comment-20261206T165630Z
- source: system
- event: promote_finalized
- children: ["I-20261205T103841Z-A"]

拆解为以下任务:
1. [I-20261205T103841Z-A](will-be-updated)
