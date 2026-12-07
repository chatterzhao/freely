---
schema_version: '1'
local_id: raw-20261205T062047Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261205T062047Z-A
platform_ids:
  gitee:
    issue_id: IL0MFI
    url: https://gitee.com/zhaoquan/freely/issues/IL0MFI
    synced_at: ''
  github:
    issue_id: '4838'
    url: https://github.com/chatterzhao/freely/issues/4838
    synced_at: '2026-12-07T09:54:47Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/ibm/issue-lifecycle-disposition-guidance/raw-20261205T062047Z/issues/I-20261205T062047Z-A.md
last_synced_comment_at:
  github: '2026-12-07T09:57:01Z'
  gitee: '2026-12-07T09:57:01Z'
hash: ''
created_at: '2026-12-05T06:20:47Z'
updated_at: '2026-12-07T10:27:48Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261205T062047Z-A
source_candidate: docs/B1-docs/raw-20261205T062047Z/candidates.md#C-20261205T062047Z-A
completed_at: '2026-12-07T10:05:00Z'
closeout_note: ''
severity: P2
---

# fix: B1 §0 与 LAWS §2C 的 issue 生命周期处置引导不完整

## fix: B1 §0 与 LAWS §2C 的 issue 生命周期处置引导不完整

| Field | Value |
|-------|-------|
| local_id | `raw-20261205T062047Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-05T06:20:47Z |
| updated | 2026-12-05T06:20:47Z |

---

> **Freely 治理**：这是 raw issue `raw-20261205T062047Z`。实现前请用 `wt-create --raw-key 20261205T062047Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 背景 / 问题

吃 freely 狗粮时，在 B1 §0「设计意图审计」判定"诉求已被实现覆盖、不继续实现"的收口路径上，暴露两处**引导不完整**，会让 AI 在"评审后不做"时选错处置方式，进而丢失本地记录或误回退：

1. **B1 §0 skill 引导不完整**：
   - 只给"二元决策：继续 / dropped"，没区分 `absorbed`（被某个 owner I-* 承接）与 `dropped`（前提被推翻/已被实现覆盖且无 I-* owner）的判据；
   - 没写**终态不变式**：每条 raw issue 必须收敛到 `absorbed|dropped`，且必须留**本地可搜索记录**（brainstorms.md §0 + raw 元数据），并要随分支 commit→merge 持久化到 develop（否则工位删除后记录丢失，AI 以后搜不到、易误回退）；
   - 没写落地机制顺序：改 phase_state → 提交 B1 文档走 pr-create→merge 持久化 → comment 双平台 → 关平台；也没写"平台关闭必须走终态（proposed 不能直接关平台）"。
   - 结果：AI 可能误用 `doc only`（其实那只是 `FREELY_SKIP_IBM_GATE` 的变更类型，不是 issue 处置态），或用 `wt-close --platform-only` 直接关平台而不落本地记录。

2. **LAWS §2C（自称"流程标识唯一事实源"）对 raw issue 终态语义有缺口**：§2C 列了 raw `phase_state: proposed | absorbed | dropped`，但只在 2a 里定义了 `candidate.status` 的 absorbed/dropped 语义，**没有 prose 定义 raw issue phase_state 终态语义**（absorbed 需 `absorbed_into=I-*` + completed_at；dropped 需 closeout_note + completed_at；platform_closed 要求终态；本地记录须持久化）。这些目前只在 `raw_metadata_contract.py` 与 B1 skill 里，truth source 反而不完整。

## 文档职责评审结论（改哪些 / 不改哪些）

- **CONSTITUTION 不改**：§11.1 明确"宪法仅定义循环边界与必须闭环，不定义产物模板、验收门细则或执行步骤"；§11.2 职责分层。把 issue 处置细则塞进宪法 = 越界。且 §2 的 active/promoted/retired 是**分支/工作树**生命周期，与 raw issue 生命周期是两回事，不应混入。
- **PROJECT_INTENT 不改**：已明确"流程标识词典与状态联动矩阵统一见 LAWS §2C"，正确地把细节委托给 LAWS。
- **LAWS §2C 补缺**：只补 raw issue 终态语义这一处缺口，不重排其它章节。这是"职责范围有、但没定义全"的真实缺口。
- **B1 §0 skill 修引导**：补 absorbed/dropped 判据 + 终态不变式 + 记录持久化 + 落地机制，并明确 doc-only 不是处置态、不能裸关平台。

## 期望（实现）

1. LAWS §2C 增补 raw issue `phase_state` 终态语义：absorbed（absorbed_into 必须为 I-* + completed_at）、dropped（closeout_note + completed_at）、platform close 要求终态、本地记录须随合并持久化。
2. B1 §0 skill 对齐：给出 继续 / absorbed / dropped 三种收束场景与判据；明确"评审后不做"必须走 absorbed 或 dropped，且必须产生并**提交**本地记录（brainstorms §0 + 元数据），不得用 doc-only 或直接关平台；补落地机制顺序。
3. 不修改 CONSTITUTION / PROJECT_INTENT（并在文档中给出不改的理由，避免后人误加）。

## 验收

- 读 B1 §0 skill 能明确：什么情况 absorbed、什么情况 dropped、必须留什么本地记录、怎么落地不丢。
- LAWS §2C 能作为 raw 终态语义的唯一事实源被 skill 引用。
- CONSTITUTION / PROJECT_INTENT 无改动，职责边界未被破坏。

## 备注

- 这是狗粮：B1 §0 引导缺陷由 freely 自己用 feedback 立项修复。
- 触发场景：raw-20261201T063244Z (IKZAKW) 在 B1 §0 判定"已被 raw-20261103T132526Z（_retry_read 包裹）/ raw-20261102T130603Z（retry 测试）实现覆盖"时暴露。

### comment-20261207T095701Z
- source: system
- event: promote_finalized
- children: ["I-20261205T062047Z-A"]

拆解为以下任务:
1. [I-20261205T062047Z-A](will-be-updated)
