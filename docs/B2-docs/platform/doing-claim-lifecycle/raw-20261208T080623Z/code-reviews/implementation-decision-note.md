# Implementation Decision Note — I-20261208T080623Z-A

- issue_id: I-20261208T080623Z-A

## Implementation Decision Note

- decision: 在 `gitee-issue.py` 增加 `preserve_doing(labels, current_names)` 纯函数与 `update --preserve-doing` 开关；`lib-platform.sh:_gitee_update` 传该开关；issue-sync 的 Gitee 标签整组替换前读回当前标签并入已存在的 `doing`。新增回归测试并接入 bin/test-all。
- why_this: issue-sync 的 `labels_for()` 只产 kind/phase/severity，`_gitee_update` 用其整组 PATCH 会抹掉活跃认领标签 `doing`（主因），而 `GiteeHandler.add_label` 已用读-改-写 preserve——两条写路径语义不一致。preserve 是最小且与 add_label 一致的修法。
- alternatives_considered: 在 shell 读-改-写（否决：逻辑分散重复造轮子）；全量租约/CAS（否决：属后续 candidate C-B/C-C，规模大）；把 remove_label 也走 preserve（否决：会令 doing 无法被摘除）。
- boundary_non_goals: 不实现并发 CAS/fencing、不对账自愈、不引入租约 TTL；不改 add_label/remove_label 语义；remove_label 不传 --preserve-doing 以保持可摘除。
- residual_risk: GET 读当前标签失败时 fail-open（保持原 labels 继续写），极端抖动下仍可能丢 doing——这正是后续 C-B（对账自愈）要补的兜底；本轮不阻断 issue-sync 主流程。真实 Gitee PATCH 行为由 add_label 既有路径确认是整组替换，故 preserve 是必要修复。