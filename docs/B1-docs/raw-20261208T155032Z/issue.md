---
local_id: raw-20261208T155032Z
kind: raw
phase_state: absorbed
platform_ids:
  gitee:
    issue_id: IL0376
    url: https://gitee.com/zhaoquan/freely/issues/IL0376
    synced_at: ''
  github:
    issue_id: '5135'
    url: https://github.com/chatterzhao/freely/issues/5135
    synced_at: '2026-12-08T15:51:30Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/selfhost-init/raw-20261208T155032Z/issues/I-20261208T155032Z-A.md
last_synced_comment_at:
  github: '2026-12-08T15:53:02Z'
hash: ''
created_at: '2026-12-03T15:57:24+08:00'
updated_at: '2026-12-08T15:53:02Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
---

# fix: [self-host] 在 freely 自身仓库执行 freely init 会把 .githooks 全部删除并崩溃

**问题场景（重点）**：self-host / 自己吃自己狗粮 —— 在 freely 项目自身执行 `freely init`（source 项目 == target 项目）。

**复现**：
```
git clone https://gitee.com/zhaoquan/freely.git && cd freely
export PATH="$PWD/bin:$PATH"
freely init --project "$PWD" --intent "$PWD/docs/PROJECT_INTENT.md" --constitution "$PWD/docs/CONSTITUTION.md" --auto --accept-default-autonomy
```

**现象**：打印 enabled git hooks: .../.githooks 后立即 `cp: cannot stat '.../.githooks': No such file or directory`，exit 1；git status 显示被跟踪的 .githooks/* 全部变成 D（被删除）。

**根因**：sync_repo_hook_assets_from_source()（docs/system/workspace/scripts/runtime/freely）先 rm -rf target 再 cp -R source target；当 source == target（自举）时先把源删掉，随后 cp 源已不存在。

**期望**：source==target 时跳过拷贝；或先拷到临时目录再原子替换；拷贝失败不得删除现有 .githooks。

**环境**：linux/arm64，git 2.33，python 3.11。

（对比：在其他独立项目上执行 init 不触发此问题——这正是本条与下一条需按场景区分的原因。）

### comment-platform-1
- source: platform
- event: mirrored

收养为 raw-20261208T155032Z，已进入 B1 生命周期：docs/B1-docs/raw-20261208T155032Z/issue.md


#### resolution-20261208T160500Z
- status: adopted
- reason: 平台收养镜像评论，仅记录 raw-key 铸造与 B1 归属；无待决内容。
- resolved_by: codebuddy
