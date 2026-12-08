---
schema_version: '1'
local_id: raw-20261207T125145Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261207T125145Z-A
platform_ids:
  gitee:
    issue_id: IL14GQ
    url: https://gitee.com/zhaoquan/freely/issues/IL14GQ
    synced_at: ''
  github:
    issue_id: '4972'
    url: https://github.com/chatterzhao/freely/issues/4972
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/ibm/feedback-edit-metadata-fidelity/raw-20261207T125145Z/issues/I-20261207T125145Z-A.md
last_synced_comment_at:
  github: '2026-12-08T04:21:12Z'
  gitee: '2026-12-08T04:21:12Z'
hash: ''
created_at: '2026-12-07T12:51:45Z'
updated_at: '2026-12-08T04:21:26Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261207T125145Z-A
source_candidate: docs/B1-docs/raw-20261207T125145Z/candidates.md#C-20261207T125145Z-A
completed_at: '2026-12-08T04:30:00Z'
closeout_note: ''
severity: P1
---

# fix: feedback edit 本地无文档时静默丢失平台完整元数据

## 问题

`freely feedback edit` 在**本地无 `docs/B1-docs/raw-<key>/issue.md`** 时（例如 `feedback create` 刚建、尚未 `wt-create --source platform` 物化的 raw——这是常态），虽然能靠平台发现完成编辑，但 discovery fallback 构造的最小临时 frontmatter 会**静默破坏平台 issue 的机器元数据**。

需要澄清两个主张：
- "必须本地有 issue 才能编辑"：**当前代码不成立**。上一轮 `raw-20261206T081327Z` 已实现 discovery fallback（`runtime/freely:25181-25186`），本地无文档时通过 `platform-adapter.py search` 发现平台编号后继续编辑。
- "本地没有文档会丢失元数据"：**属实，是真 bug**。根因不是"缺少本地文档"本身，而是 fallback 只用了 search 结果、没读平台真实 body。设计目标（平台为真相源、可直接编辑平台 issue）是对的，实现有缺陷。

## 证据（2026-12-07 实测 + 代码核对）

1. discovery 阶段 `platform-adapter.py:474-476` 的 `gh issue list` 只取 `number,title,url`，**不含 body**，所以拿不到元数据。
2. `feedback_edit_discovery.py:47-60` 构造的临时 frontmatter 只有 4 个字段（`schema_version/local_id/kind/platform_ids`），且 `workflow_kind` 写死为 `raw`。
3. edit 分支的元数据保留逻辑 `runtime/freely:25205-25217` 用正则 `^workflow_kind:\s*(fix|feature)\s*$` 从临时文件提取，`raw` 匹配不到 → 降级为 `unknown`。
4. 本地复现（直接调用 discovery 模块 + 该逻辑）：提取结果 `workflow_kind = 'unknown'`；推送 body 为：
   ```
   ---
   schema_version: '1'
   local_id: raw-<key>
   kind: raw
   platform_ids: ...
   ---

   workflow_kind: unknown

   {新正文}
   ```
5. 平台 body 现行格式是 `<!-- freely-raw-meta: {20 字段} -->` + `<!-- workflow_kind: fix|feature -->`（`#4958`/`#4960` 实测，格式由 `raw-20261205T074157Z` 迁移）。第 4 步的 YAML frontmatter 会**整块覆盖**不可见注释：severity、phase_state、created_at、updated_at、primary_platform、author、channel 等平台权威字段全部丢失，并把格式回退到已被迁移掉的旧形态。
6. 修复可行性：`fetch_issue`（`platform-adapter.py:541/:933/:1419`）可读回完整 body；统一契约 `issue_create_contract.parse_machine_metadata` / `platform_body` 已在 `:1969-1981` 被 pull 侧使用。
7. 现有 open raw 无同类项；`raw-20261205T074157Z` 只覆盖创建/物化侧格式，`raw-20261206T081327Z` 只覆盖 discovery 存在性，都不覆盖 edit 侧元数据保真。

## 影响

- 所有 `feedback create` 新建、未物化的 raw，只要有人执行 `feedback edit --body`，平台 issue 的完整机器元数据被静默降级/覆盖；且无法自愈——第二次 edit 时 discovery 仍只能从 search 拿 `number/title/url`。
- 这些字段是 `issue-sync`、`wt-create --source platform`、raw reconciliation 的输入；损坏后跨文档一致性判定漂移，且不会报错（静默）。
- `workflow_kind` 变 `unknown` 后，后续按 fix/feature 区分的 RED/GREEN 工作流语义失效。

## 期望

**推荐修复形态（拉取—编辑—回传，而非骨架覆盖）**：本地无文档时，把平台 issue 的完整 body 拉取到**临时目录**（`mktemp` 到 `$TMPDIR`，不写 `docs/B1-docs/`、不污染工作树），在这个完整副本上应用用户请求的字面修改（替换 human body / title，其余字节不动），再把完整结果回传平台。这样是"在真实内容上做定点编辑"，而不是"用 search 得到的 4 字段最小骨架覆盖平台正文"——后者正是本次元数据丢失的直接成因。该形态与 `feedback create` 的工作方式一致（不落本地项目目录），且满足 `raw-20261206T081327Z` 的"不要求本地文档"约束。

### 物化与上传通道（复用现有工具链，勿重造）

- **物化层已存在**：`docs/system/workspace/scripts/sync/platform-adapter.py pull <raw_key> <target_dir>` （`bin/raw-issue-pull --target` 的底层）已能把平台完整 body 物化到任意目录；`pull_raw_issue()` 用 `_parse_machine_body()` + `RAW_METADATA_FIELDS` 校验保证 20 字段与 workflow_kind 保真。edit 应复用此物化层到 `$TMPDIR`，而不是自造 search + 最小骨架。注意 `bin/raw-issue-pull` wrapper 层的分支拦截（仅 fix/* / feature/* 且分支含 raw-key）与 claim assignee / title 归一化副作用属于工位创建语义，不适用于"编辑平台现有 issue"；edit 应直接调 adapter pull 或仅复用其解析层，不得引入这些写副作用。
- **三类编辑对象 / 两条上传通道**：标题与 body 走 `platform-adapter.py update-issue <local_id> <platform_ids> <title> <body>`（GitHub `gh issue edit --title/--body`，空值跳过，只改 title 不会清空 body）；评论新增走 `platform-adapter.py comment <local_id> <body>`（`add_comment`）；评论删除走 `platform-adapter.py delete-comment <local_id> <platform> <comment_id>`。三者不可混用同一个"覆盖 body"调用。
- **平台无原地编辑评论 API**（全仓 grep 确认无 update-comment / edit-comment）；因此"编辑评论"的语义只能定义为"删除旧评论 + 新增新评论"，CLI 与文档须讲清，不得承诺原地修改。`feedback` CLI 当前只有 `create` 与 `edit --title/--body`，没有评论入口；若要支持评论编辑需显式扩展 CLI 契约。

1. 本地无文档时，discovery fallback 不得仅用 search 的 `number/title/url` 构造最小 frontmatter；应以发现的 `platform_ids` 通过 `fetch_issue` 读回平台真实 body，用统一契约 `issue_create_contract.parse_machine_metadata` 解析出完整元数据与 workflow_kind，再进入 edit 流程。
2. edit 的 body 重写必须复用统一契约 `issue_create_contract.platform_body()`，保持 `<!-- freely-raw-meta -->` 不可见注释格式与全部字段，不得回退到 `---` YAML frontmatter。
3. workflow_kind 取自平台元数据；确实取不到时 fail-closed 非零退出并给出明确错误，不得静默写 `unknown`。
4. 保留"本地无文档也能直接编辑平台 issue"的能力，不得把 `wt-create` / 本地文档设为前置条件。
5. 补契约测试：无本地文档 + `edit --body` 后平台 body 的 20 字段与 workflow_kind 与编辑前一致，仅人类正文被替换；workflow_kind 缺失时非零退出；`--title` only 编辑不触碰 body 元数据。
6. 标题、body、评论三类编辑分别走对应上传通道；只改其一不得触碰其余。评论编辑按"删除 + 新增"实现并显式告知用户平台无原地编辑能力；CLI 若不支持评论入参，须在错误提示中说明可用 `platform-adapter comment` / `delete-comment`。

## 明确边界

- 不回滚 `raw-20261206T081327Z` 的 discovery 能力。
- 不改变 `issue_create_contract.py` 作为元数据格式单一真源的所有权。
- 与 `raw-20261206T081327Z`（discovery 从无到有）、`raw-20261205T074157Z`（正文可读性/不可见注释迁移）独立，不合并。
- 不引入显式 waiver / scope-skipping。

> **Freely 治理**：这是 raw issue `raw-20261207T125145Z`。实现前请用 `wt-create --raw-key 20261207T125145Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261208T042112Z
- source: system
- event: promote_finalized
- children: ["I-20261207T125145Z-A"]

拆解为以下任务:
1. [I-20261207T125145Z-A](will-be-updated)
