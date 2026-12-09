---
schema_version: '1'
local_id: raw-20261130T150738Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261130T150738Z-A
platform_ids:
  gitee:
    issue_id: IKZ4S0
    url: https://gitee.com/zhaoquan/freely/issues/IKZ4S0
    synced_at: ''
  github:
    issue_id: '4927'
    url: https://github.com/chatterzhao/freely/issues/4927
    synced_at: '2026-12-07T04:37:43Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/package-bootstrap-guidance/raw-20261130T150738Z/issues/I-20261130T150738Z-A.md
last_synced_comment_at:
  github: '2026-12-07T04:44:03Z'
  gitee: '2026-12-07T04:44:03Z'
hash: ''
created_at: '2026-11-30T15:07:38Z'
updated_at: '2026-12-07T04:44:09Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261130T150738Z-A
source_candidate: ''
completed_at: '2026-12-07T04:44:02Z'
closeout_note: ''
severity: P2
---

# fix: freely-package 在缺少 .freely/tool-boundary-bootstrap.md 时打包中止

## fix: freely-package 在缺少 .freely/tool-boundary-bootstrap.md 时打包中止

| Field | Value |
|-------|-------|
| local_id | `raw-20261130T150738Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-11-30T15:07:38Z |
| updated | 2026-11-30T15:07:38Z |

---

> **Freely 治理**：这是 raw issue `raw-20261130T150738Z`。实现前请用 `wt-create --raw-key 20261130T150738Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象
在已有 .freely/config.toml（但从未执行 set-tool/init 物化 tooling）的机器上运行 bin/freely-package，allowlist 校验阶段报：
[ERROR] missing file: .freely/tool-boundary-bootstrap.md
[ERROR] 1 allowlist path(s) not found — packaging aborted

## 影响
该文件由 write_project_tool_boundary_bootstrap_file 在 set-tool/init 物化 tooling 时生成，gitignored 且 seed required=false；缺少时打包 fail-closed，开发机首次打包即被阻断，且错误信息未提示修复命令。

## 期望
缺失时给出明确修复指引（执行 freely set-tool 或 init 物化 tooling），或 package 自身按 allowlist owner 规则生成占位文件；不得静默跳过。

## 复现
1. 全新 worktree（config.toml 已由 wt-create 放入，未跑 set-tool）
2. bash bin/freely-package --version <ver> --home <tmp> --output <tmp>/out
3. 观察 allowlist 校验失败

## 发现上下文
Windows Git Bash 下验证 UTF-8 契约（raw-20261130T095609Z）时发现；与编码无关，属安装态/打包引导缺口。

### comment-platform-1
- source: platform
- event: mirrored

补充证据（2026-12-05）

`pr-merge-guarded develop fix/raw-20261204T105048Z-selfhost-closeout-meta` 合并成功后，末尾 `refreshing packaged install state` 仍失败：

```
[package] version: 20261205T1247Z-nightly
[seed-parity] OK: 1 gitignored allowlist path(s) all seeded
[runtime-file-parity] OK: 0 runtime-referenced top-level file(s) all packaged
[ERROR] missing file: .freely/tool-boundary-bootstrap.md
[ERROR] 1 allowlist path(s) not found — packaging aborted
[MERGE-GUARD] warning: install-state refresh failed; run freely-package --version auto --activate
```

影响：合并本身 rc=0 且 develop 已推双平台，但本机安装态未刷新，后续 `freely` 命令仍来自旧包。请在本 raw 的修复中保证 bootstrap 种子文件在打包/安装态刷新时可靠存在（或与 allowlist 对齐），不要把错误降级为静默成功。

#### resolution-20261209T070205Z
- status: adopted
- reason: 已由 I-20261130T150738Z-A 落地并在 test-pre-merge 工位验证：缺 `.freely/tool-boundary-bootstrap.md` 时生成占位并打印 WARNING，打包 rc=0；未知 allowlist 缺失仍 fail-closed。同步 develop f54765dd2 后重跑回归 6/6 PASS。
- resolved_by: dsh-agent


### comment-20261207T044402Z
- source: system
- event: promote_finalized
- children: ["I-20261130T150738Z-A"]

拆解为以下任务:
1. [I-20261130T150738Z-A](will-be-updated)
