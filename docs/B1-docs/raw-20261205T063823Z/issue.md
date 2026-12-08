---
schema_version: '1'
local_id: raw-20261205T063823Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261205T063823Z-A
platform_ids:
  gitee:
    issue_id: IL0MIH
    url: https://gitee.com/zhaoquan/freely/issues/IL0MIH
    synced_at: ''
  github:
    issue_id: '5065'
    url: https://github.com/chatterzhao/freely/issues/5065
    synced_at: '2026-12-08T12:38:06Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/external-issue-adoption/raw-20261205T063823Z/issues/I-20261205T063823Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-05T06:38:23Z'
updated_at: '2026-12-08T12:42:47Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261205T063823Z-A
source_candidate: ''
completed_at: '2026-12-08T12:45:00Z'
closeout_note: ''
severity: P2
---

# feat: 收养外部平台 issue（无 raw-key）进入 B1 生命周期

## feat: 收养外部平台 issue（无 raw-key）进入 B1 生命周期

| Field | Value |
|-------|-------|
| local_id | `raw-20261205T063823Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-05T06:38:23Z |
| updated | 2026-12-05T06:38:23Z |

---

> **Freely 治理**：这是 raw issue `raw-20261205T063823Z`。实现前请用 `wt-create --raw-key 20261205T063823Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 背景 / 问题

用户会**直接在平台（Gitee/GitHub）上手建 issue**，这类 issue 没有 `raw-<key>`（既不是 raw、也不是 I-*）。按设计意图，freely 应当能**收养**它们进入 B1 生命周期：给它们 mint 一个 raw-key → 把标题改成规范的 `[RAW-<key>] <human title>` → 物化本地 `docs/B1-docs/raw-<key>/issue.md` → 走 B1 §0 判定（做/不做）→ **无论做还是不做，本地和平台都要留下记录**，让别人知道这条外部 issue 被怎么处理了。

但当前代码**没有实现这套收养流程**，只做了"对已含 raw-key 的 issue 规范化标题"：

- `docs/system/workspace/scripts/runtime/task-lifecycle-scan.py`（1c「platform-only」分支）：
  ```python
  rk = extract_raw_key(pi.get("title","") + "\n" + pi.get("body",""))
  if not rk:
      continue   # ← 无 raw-key 的外部 issue 被直接跳过，不进扫描/不收养
  ```
  只有"已含 raw-key 但本地无目录"的才会被标成 1c 并提示 `raw-issue-pull`。
- `docs/system/workspace/scripts/runtime/raw_title_normalize.py`：`if not found_key: skipped.append("... no raw-<key> in title or body"); continue` —— 只对已有 raw-key 的重写标题（且 `_is_raw_identity` 只认 owning issue，避免误改 I-*）。
- `docs/system/workspace/scripts/lifecycle/raw_reconciliation.py::_title_lacking_identity_diagnostic`：只在"已知 raw_key"时提示 `issue-sync normalize-titles --raw-key <k>`，无法为无 key 的 issue 铸造 key。

结论：**"无 raw-key 的外部平台 issue"目前对 freeely 不可见/不处理**，用户手动建的 issue 不会进入 B1，也不会在本地留任何记录——用户无法知道它"被怎么处理"。

## 期望（实现）

新增"收养外部平台 issue"能力（入口建议并入 `freely task-source-scan` 的发现阶段，或独立 `freely issue-adopt` / `issue-sync adopt`）：

1. 对配置平台上 **OPEN 且无 raw-key** 的 issue，mint 一个 raw-key（用发现时刻时间戳，符合 `YYYYMMDDTHHMMSSZ`），**不要**从 created_at 猜身份。
2. 标题规范化为 `[RAW-<key>] <human title>`（复用 `sync/raw_title_contract.py::canonical_raw_title`），平台写仅走 `platform-adapter.py`。
3. 物化本地 `docs/B1-docs/raw-<key>/issue.md`（元数据 author/channel 标 `platform`，platform_ids 回填该平台 issue_id + url，phase_state=proposed），把原 body 作为 body。
4. 路由到 B1 §0：按 B1 skill 判定 做/不做；**做**→正常 candidate→B2…；**不做**→absorbed/dropped（终态 + closeout_note）。
5. 无论哪种结果，都按 §2C 终态不变式：本地 brainstorms/metadata 持久化（随分支 commit→merge 落 develop）+ 平台 comment 留证 + 关平台 issue。**不允许只关平台不落本地**。

## 边界 / 不做

- 不改 CONSTITUTION / PROJECT_INTENT（外部 issue 收养属流程能力，归 LAWS §2C + skill）。若 `LAWS §2C` 缺"外部 issue 收养"相关终态/归属描述，可一并补。
- 不破坏现有"已有 raw-key 的标题规范化"与"I-* 不误改"的保护（`_is_raw_identity`）。

## 验收

- 在 Gitee/GitHub 手动建一个**无 raw-key** 的 issue，跑收养入口：
  - 平台标题变为 `[RAW-<key>] <原名>`；
  - 本地生成 `docs/B1-docs/raw-<key>/issue.md`（platform_ids 指向原 issue）；
  - B1 §0 能对其判 dropped/continue；
  - dropped 时本地记录随 PR merge 落 develop + 平台有 comment + 平台 issue 关闭；
  - continue 时正常进入 candidate/B2。
- 现有 raw/I-* 行为不回退（title normalize 单测仍绿）。

## 备注

- 触发场景：核查"freely 能否处理平台上非 raw、非 I-* 的外部 issue（改标题 + B1 §0 + 本地/平台记录）"时确认未实现。
- 关联：与「B1 §0 dropped 引导不完整」(raw-20261205T062047Z / IL0MFI) 同属 issue 生命周期处置面，但 scope 不同（本条=外部 issue 收养入口）。
