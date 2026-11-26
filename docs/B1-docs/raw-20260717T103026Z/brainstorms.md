---
b1_id: B1-20260717T103026Z
phase_state: dropped
source_raw: raw-20260717T103026Z
source_url: https://github.com/chatterzhao/freely/issues/3973
produced_candidate: ''
created_at: 2026-11-26
---

# B1_IBM（重复副本判定）: worker launch verification blocked systemically

> **重复判定**：本 issue（round 040 首次发现）与 `raw-20260717T121710Z`（#3977，round 042 续报）
> 同根因、同症状、无独立诉求。`.freely/goal-arch-debt.md:23,1864` 已明确「#3973→3977（重复）」。
> 规范判定见 `docs/B1-docs/raw-20260717T121710Z/brainstorms.md`（整簇 dropped，覆盖者 #3210 / `dc05ec9da` / `7fd1c9f47`）。
> 本副本按重复关闭，不单独修复、不单独占轮次。

## 0. 设计意图审计（先于方案）

- 关键词族: `manager_worker_launch_verification_blocked` / `VERIFICATION_METADATA_PRESENT`（本 issue 与 #3977 正文逐字同源）；覆盖者 `raw-20260621T090002Z` / #3210。
- 多文档交叉: 本 issue 是自己簇的早期副本，不是独立证据源；不以其作为「仍成立」依据。
- 矛盾清单: 历史 triage 将其列为独立 proposed，但 goal 文档已判重复；以 goal 文档 + 规范判定为准。
- 二元决策: **dropped（重复副本）**，无独立覆盖者需求。

## 0.1 全局适配四问

- Q1 治理元数据修复；Q2 不接管 runtime 判定权；Q3 无（不新增第二套语义）；Q4 不改门禁。

## 结论

- 重复副本，随 #3977 规范判定一并 dropped。
