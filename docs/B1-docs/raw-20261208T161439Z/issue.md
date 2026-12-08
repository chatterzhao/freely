---
local_id: raw-20261208T161439Z
kind: raw
phase_state: absorbed
platform_ids:
  gitee:
    issue_id: IL03NV
    url: https://gitee.com/zhaoquan/freely/issues/IL03NV
    synced_at: ''
  github:
    issue_id: '5148'
    url: https://github.com/chatterzhao/freely/issues/5148
    synced_at: '2026-12-08T16:15:47Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/doctor-install-state/raw-20261208T161439Z/issues/I-20261208T161439Z-A.md
last_synced_comment_at:
  github: '2026-12-08T16:17:18Z'
hash: ''
created_at: '2026-12-03T16:19:57+08:00'
updated_at: '2026-12-08T16:17:18Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
---

# fix: [dev git checkout] freely doctor 报 install_state MISMATCH（versions/lates

**问题场景（重点）**：从源码 `git clone` 得到 freely（dev 模式，非 `freely-package` 安装版）后，直接 `freely doctor --project <p>`。

**现象**：doctor 末尾输出：
```
install_state: MISMATCH
{
  "ok": false,
  "errors": [
    "dangling latest: <freeely>/versions/latest does not resolve to a version directory"
  ]
}
[ERROR] install state is out of sync; run: freely-package --version auto --activate
```

**问题**：在纯源码 checkout 上，install-state（已打包激活的版本目录）天然尚未建立，doctor 却把它当作 out-of-sync 错误报出，容易让刚上手/调试的人误以为环境坏了。

**期望**：dev（未打包）模式下豁免 install-state 校验，或降级为 info 并给出清晰指引（“源码模式无需 install_state，或运行 freely-package --activate 切到安装版”）；不应让源码调试/doctor 被 install-state 卡住。

**环境**：linux/arm64，源码 git checkout（非打包安装）。

### comment-platform-1
- source: platform
- event: mirrored

收养为 raw-20261208T161439Z，已进入 B1 生命周期：docs/B1-docs/raw-20261208T161439Z/issue.md


#### resolution-20261208T163500Z
- status: adopted
- reason: 平台收养镜像评论，仅记录 raw-key 铸造与 B1 归属；无待决内容。
- resolved_by: codebuddy
