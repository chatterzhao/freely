---
schema_version: '1'
local_id: raw-20261210T082608Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T082608Z-A
platform_ids:
  github:
    issue_id: '5262'
    url: https://github.com/chatterzhao/freely/issues/5262
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/cli/feedback-platform-config/raw-20261210T082608Z/issues/I-20261210T082608Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:26:09Z'
updated_at: '2026-12-11T10:32:59Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T082608Z-A
source_candidate: ''
completed_at: '2026-12-11T10:10:00Z'
closeout_note: ''
severity: P0
---

# fix: freely feedback 用 $SELF_ROOT 读平台配置，安装态下任何外部项目都无法提 raw issue

## 复盘说明

本 issue 初版未检索项目设计记录即提交，现已按 `docs/B1-docs`、`docs/B2-docs`、git 历史与 HEAD `99444fe81` 复核后重写。

## 硬约束：runtime 行数门禁已超预算

`bin/check-runtime-size` 在 HEAD 已是红的：`docs/system/workspace/scripts/runtime/freely` **27309 行 > 预算 27166**（`docs/system/workspace/scripts/runtime/.size-budget`）。门禁要求「extract a subcommand into bin/<cmd>; do not raise the budget」。因此任何修复若要改 `freely` 本体，必须**净减行**或把子步骤抽到 `bin/`、`scripts/runtime/*.py`；`freely_config.py` / `freely_user_env.py` 等独立文件不受此限。

## 结论（复盘后）

**valid-bug。** 初版描述准确，但缺少「外部项目是否被支持」这一前提论证，也漏了 `feedback create` 不写本地 issue.md 的事实。

## 现状证据（HEAD 99444fe81）

`freely:25556`（`cmd_feedback` create 分支）：

```bash
_platforms="$("$SELF_ROOT/docs/system/workspace/scripts/runtime/freely_config.py" print --project "$SELF_ROOT" 2>/dev/null | grep '^FREELY_REPO_PLATFORMS' ...)"
[[ -n "$_platforms" ]] || { log_error "no platforms configured. Run 'freely start' to auto-detect from git remotes."; return 1; }
```

`--project` 传的是 `$SELF_ROOT`。自举时 `$SELF_ROOT` 恰好等于项目根，行为正确；安装态下 `$SELF_ROOT` 是 `~/.freely/versions/<ver>`，那里没有 `.freely/config.toml`，于是**任何外部项目**都得到：

```
[ERROR] no platforms configured. Run 'freely start' to auto-detect from git remotes.
```

而目标项目的 config.toml 明明已由 init 写好平台：

```
$ python3 .../freely_config.py print --project <dogfood>
FREELY_REPO_PLATFORMS = "github,gitee"
```

## 外部项目是支持场景（前提成立）

- `docs/B1-docs/raw-20260707T065926Z/issue.md:36` 把 feedback 的执行位置定义为「项目根目录（任意可写工位）」，并未限定自举。
- `raw-20261205T063823Z`（GH #5065）「收养外部平台 issue，铸造 raw-key，进入 B1 生命周期」；`raw-20261208T16xxxx` 整批 issue 都是「新项目 bootstrap / 其他项目 init」场景。
- `AGENTS.md` 明确禁止 `gh issue create`，`freely feedback` 是 raw issue 的**唯一**入口。入口在外部项目上不可用，等于该场景没有 intake。

## 一处需要更正的细节

初版未提：**`feedback create` 根本不写本地 `issue.md`**。`freely:25590` 附近的注释说明它复用 `issue_create_contract.py` 渲染平台 body，「so we hand it the text we would have written locally instead of a second hand-rolled renderer」—— 本地文件留给 `issue-sync create <local_id>` / B1 intake。因此 `feedback edit`（`:25304-25311`）在本地文件不存在时会回落到 `platform-adapter.py search <raw_key>` 做平台发现，这条路径实测可用，**不是 bug**。但它同样用 `$SELF_ROOT/docs/B1-docs/...` 定位本地文件，语义上应与 create 保持一致（都指向被管理项目或都指向 freely root，需明确）。

## 修复方向

`--project` 改为 **project root**（`resolve_project_or_fail` 的结果或显式 `--project`），自举时二者相同故无回归；同时补一个「在外部项目执行 feedback」的回归用例（`bin/test-all` 目前没有）。行数预算见上，修复应在 `freely` 内净减行或外抽。

## 建议 severity

维持 P0 —— 这是外部项目唯一的 raw issue 入口。

> **Freely 治理**：这是 raw issue `raw-20261210T082608Z`。实现前请用 `wt-create --raw-key 20261210T082608Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
