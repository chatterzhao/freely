---
schema_version: '1'
local_id: raw-20261205T074157Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261205T074157Z-A
platform_ids:
  github:
    issue_id: '4842'
    url: https://github.com/chatterzhao/freely/issues/4842
    synced_at: ''
  gitee:
    issue_id: IL0MVT
    url: https://gitee.com/zhaoquan/freely/issues/IL0MVT
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/gate/raw-issue-body-readability/raw-20261205T074157Z/issues/I-20261205T074157Z-A.md
last_synced_comment_at:
  github: '2026-12-07T02:32:42Z'
  gitee: '2026-12-07T02:32:42Z'
hash: ''
created_at: '2026-12-05T07:41:57Z'
updated_at: '2026-12-07T02:32:48Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261205T074157Z-A
source_candidate: ''
completed_at: '2026-12-07T02:32:41Z'
closeout_note: ''
severity: P2
---

# fix: raw issue 正文 Markdown 格式可读性

workflow_kind: fix

## fix: raw issue 正文 Markdown 格式可读性

| Field | Value |
|-------|-------|
| local_id | `raw-20261205T074157Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-05T07:41:57Z |
| updated | 2026-12-05T07:41:57Z |

---

> **Freely 治理**：这是 raw issue `raw-20261205T074157Z`。实现前请用 `wt-create --raw-key 20261205T074157Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 背景 / 问题

`feedback` / `issue-sync` 生成平台 issue 正文时，`docs/system/workspace/scripts/sync/issue_create_contract.py::platform_body()` 会把整段**机读元数据**当成**人读正文**发布到平台。当前一份新 raw issue 的正文顶部是这样的（以 ACP 配置 `raw-20261205T071215Z` / Gitee `IL0MPD` 为样本）：

```markdown
---
schema_version: '1'
local_id: raw-20261205T071215Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261205T071215Z-A
platform_ids:
  gitee:
    issue_id: IL0MPD
    url: https://gitee.com/zhaoquan/freely/issues/IL0MPD
    synced_at: ''
  github:
    issue_id: '4840'
    url: https://github.com/chatterzhao/freely/issues/4840
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-05T07:12:15Z'
updated_at: '2026-12-05T15:18:14+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: ''
closeout_note: ''
severity: P2
---

workflow_kind: feature

## feat: ACP 工具配置改 git-untracked ...

| Field | Value |
|-------|-------|
| local_id | `raw-20261205T071215Z` |
| kind | `raw` |
| phase_state | `absorbed` |
| canonical | `none` |
| created | 2026-12-05T07:12:15Z |
| updated | 2026-12-05T15:18:14+08:00 |

---

> **Freely 治理**：这是 raw issue `raw-...`。实现前请用 `wt-create --raw-key ...` ...

## 背景 / 问题
...
```

具体缺陷：

1. **完整 YAML frontmatter 裸 dump 进正文**。平台（GitHub/Gitee）不解析 frontmatter，于是这段 `key: value` 被原样显示；而且 `---` 在 Markdown 里会把相邻文本行渲染成标题/分隔线（`closeout_note: ''` 下面的 `---` 会把上一行变成二级标题）——读者第一眼看到的是一坨"像标题的元数据"，正是"元数据好像是 H1 级标题，不对"的来源。
2. **泄露内部字段**：`platform_ids` / `synced_at` / `hash` / `session_refs` / `channel` / `author` / `promoted_children` 这些是**只有本机/lifecycle 才需要**的字段，不该出现在平台正文里。
3. **`workflow_kind: feature` 裸行**：内部标记，读者看不懂。
4. **`## <title>` 重复标题**：平台本就把标题显示在最上方，正文再 `##` 一遍是冗余。
5. **`| Field | Value |` 表与上面 frontmatter 完全重复**（local_id/kind/phase_state/canonical/created/updated 出现两次）。
6. 结果：同一份元数据出现**两遍**（YAML + 表），真内容（背景/期望/验收）被压到很下面，首屏几乎全是机器数据。

## 期望（好阅读的格式）

> 具体格式由本 issue 的 B1 §0 定稿；以下是方向与硬约束。

- **正文顶部不再 dump 完整 frontmatter**。身份由三处承载：平台标题 `[RAW-<key>] <human title>`、labels（`kind/*`、`phase/*`、`severity/*`）、以及一个**极简、工具可稳定解析**的标记。
- **不重复标题**（平台已显示）。
- **去掉与 frontmatter 重复的 `| Field | Value |` 表**；如需展示 `created`/`updated`，收进末尾一个紧凑的"元数据"小节。
- **内部字段（platform_ids/synced_at/hash/session_refs/channel/author/promoted_children 等）绝不进平台正文**。
- `workflow_kind` 若仍被工具依赖 → 用 HTML 注释 `<!-- workflow_kind: fix -->` 之类**不可见**形式承载，不显示给读者。
- 治理提示压缩成**一行**，放末尾。
- 正文以 `## 背景 / 期望 / 验收` 等正常 Markdown 组织，层级清晰、首屏即实质内容。

### comment-20261207T023242Z
- source: system
- event: promote_finalized
- children: ["I-20261205T074157Z-A"]

拆解为以下任务:
1. [I-20261205T074157Z-A](will-be-updated)
