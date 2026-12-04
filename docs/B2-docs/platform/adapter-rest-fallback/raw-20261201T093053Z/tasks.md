# Tasks — I-20261201T093053Z-A

- T1 实现 `_github_with_fallback(action, candidates)`：错误分类（permission/ambiguous/other）、顺序执行、reasons 聚合、strategy 返回；`create/update/comment/close` 接入。
- T2 REST 候选实现：create POST `/issues`、comment POST `/issues/{n}/comments`、close PATCH `/issues/{n}` state=closed、update PATCH `/issues/{n}`；标签 bootstrap POST `/labels`（422 忽略）。
- T3 幂等：ambiguous → REST GET `issues?state=all&per_page=50` + identity 正则查重；命中返回 `status=existing, strategy=dedupe`；permission → 直接 REST。
- T4 测试：`test-platform-adapter-write-fallback.py`（unit: 顺序/strategy/聚合/dedupe/label/delete；`--cli`: bash+PATH gh stub 的 issue-sync create 双场景）。
- T5 station：ff 到 fix tip → `freely test-gate run`；真实 PAT 探针（`[PROBE-adapter-rest-fallback]` create→回读→close+注释；不可用时 SKIP+理由）。
- T6 文档：prd/I-issue/pre-tests/tasks/code-review + decision note；证伪证据落 `verification/test-evidence/`。
- T7 guarded PR：`pr-create-guarded` → `pr-review-guarded` → `pr-merge-guarded` → `wt-close`；双平台 issue 状态同步。

依赖：T1→T2→T3→T4→T5→T7；T6 随行。
