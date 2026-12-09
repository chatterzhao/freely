---
issue_id: I-20261208T061941Z-A
issue_path: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/issues/I-20261208T061941Z-A.md
phase_state: completed
---

- issue_id: I-20261208T061941Z-A
- issue_path: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/issues/I-20261208T061941Z-A.md

## Implementation Decision Note

- decision: 产出 API 使用矩阵作为可验收交付物；`GiteeHandler._api` 改为 Bearer header + 复用 `request_timeout_secs()`（可配），枚举调用传短 timeout；新增 `gitee-issue.py label` 子命令（add/remove/list/replace，JSON 数组 body + 逗号批量 DELETE），Handler 的 add_label/remove_label 改单次原子写并删除 `_current_labels`；`ensure_pr`/`list_open_issues`/`list_open_issue_records` 补有界降级；`merge_pr`/`close_pr` 书面评估后保留 skipped。
- why_this: 实测/Swagger 可见定义证明 v5 有原子 label 端点，读-改-写在 doing 抢占/释放与 issue-sync 回填并发下会 lost-update；URL token 与硬编码 20s 与 #4281 安全约定及可配策略冲突；全量枚举是 #4976 卡死根因，必须短 timeout + fail-fast。矩阵让每项决策可验收。
- alternatives_considered: ① `_api` 直接调 `api_request`——否决：后者 HTTP 错误抛 `SystemExit`（BaseException），`create_pr`/`ensure_pr` 的 `except Exception` 捕获不到，会击穿 PR 门禁，且返回结构从 `(status,json)` 变裸 json；② label 保留读-改-写仅加读超时——否决：竞态未解；③ 用搜索替代 `list_open_issue_records`——否决：`/search/issues` 必须有关键词 `q`，无法表达「全体」，会把未覆盖副本误判为已关闭。
- boundary_non_goals: 不改 get/list/create/update/comment/delete-comment/close/reopen/delete-branch 语义；不实现 `search_all_platform_open_issue`；不改 B0/B1 skill；不实现 merge_pr/close_pr；不硬编码平台列表；不引入 waiver/scope-skipping；本工位不执行 pr-create/pr-merge。
- residual_risk: ① label 的 `already` 字段不再返回（原子 POST 幂等，不再预读），下游只读 `status` 不受影响；并发互斥仍由 doing 状态机负责，原子写只消除 lost-update，不提供互斥锁。② JSON 数组 body 形态依据 Swagger 可见定义与只读实测；若 Gitee 网关对 form 与 JSON 的兼容策略变化，需重跑 `test-gitee-issue-label.py` 的传输断言。③ 枚举保留 20 页硬上限（非无上限重试），极端大仓仍可能漏副本，由 short timeout + `read_health` 显式暴露 degradation，不静默当作无命中。④ `merge_pr`/`close_pr` 仍为能力缺口：合并权归 `pr-merge-guarded`，close 端点契约未实测确认，留待后续 raw 独立评估。
