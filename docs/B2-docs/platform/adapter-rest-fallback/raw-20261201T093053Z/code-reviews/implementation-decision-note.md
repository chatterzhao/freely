# Implementation Decision Note — I-20261201T093053Z-A

- issue_id: I-20261201T093053Z-A

## Implementation Decision Note

- decision: 在 `platform-adapter.py` 的 GitHubHandler 建立**有序候选链**（GraphQL → REST），写动作首个成功即返回并记录 `strategy`；权限类失败自动进入 REST；不确定失败（超时/5xx）先按身份正则查重再创建；全失败聚合 `graphql:`/`rest:` 双原因；`delete_issue` 保持 GraphQL-only 并输出固定标记。
- why_this: 同 token REST 201 vs GraphQL 403（2026-12-01 实测），且 list 读取已有 REST 回退先例（`_open_issue_records_via_rest`）。只修 create 会留下 comment/close/edit 的同类失败；换 classic PAT 与 GitHub 推荐认证方式相悖。
- alternatives_considered: A 只换 create（否决：其余写动作继续失败）；C 换 classic PAT / GitHub App（否决：认证倒退，且用户期望“自动回退”）。
- boundary_non_goals: Gitee handler（urllib 纯 REST）不改；第三层“直接 HTTP”候选只留结构位；GitHub `add_label`（标签更新）缺口另案。
- idempotency: 仅 `ambiguous`（timeout/5xx）触发查重：REST GET `issues?state=all&per_page=50` + identity 正则 `^\[(?:RAW|I)-\d{8}T\d{6}Z(?:-[A-Z])?\]`（与 `search_raw_issue` 同语义）。权限类失败确定未创建，直接 REST，不查重。
- labels: GitHub 不自动建标签（adapter 既有注释 :313）。REST 路径先 `POST /repos/{repo}/labels`（422 已存在忽略）再建单，建单后 `GET /issues/{n}` 回读并随回执返回 `labels`；单元测试断言集合相等。
- delete: GitHub REST 无 issue 删除端点。错误文本固定包含 `REST fallback unavailable for delete: no GitHub REST endpoint`，并断言 REST 候选零调用。
- verification: `test-platform-adapter-write-fallback.py` 22 ok / 0 failed（unit 20 + CLI 2）；RED 基线 3 ok / 17 failed（`verification/test-evidence/AT-RED-pre-fix.log`），GREEN `verification/test-evidence/AT-001..005-GREEN.log`。
- pre-existing_failures: `test-platform-sync-entrypoint.py`、`test-issue-sync-modules.py`、`test-single-platform-materialize.py`、`test-issue-sync-batch-closeout.py` 在 develop 基线上失败集相同（Windows 测试基础设施问题，属 raw-20261201T054157Z 车道，集中在本分支之前合并的 R1 分支上修复）。
- inbound_regression_repairs:
  - `bin/freely-package`：bootstrap lane（073134Z）把 `bootstrap_contract.py` 的三处调用改为无条件执行，任意不含该文件的项目根打包即 rc=2（`test-obs-ops-backlog` fake-root 现场）。改为“存在才 canonical/check-output，缺失回退物理路径与前缀规则”，恢复打包对任意项目根的语义。
  - `test-obs-ops-backlog.py`：打包子进程改用 `wbs.posix_path` 传参（与 R1 的测试→bash 契约一致），不再把 Windows 反斜杠路径交给 bash。
  证据：`verification/test-evidence/inbound-fix-obs-ops.log`（11 ok / 0 failed）与 `test-windows-bootstrap.py`（5 tests OK）、`unit/run.sh bootstrap`（9 ok）。
- inbound_develop_regressions (bootstrap 073134Z merge, e666f7207):
  - `runtime/freely` 超行数预算（27199 > 27166）：抽出 `bin/python-yaml-check`（PyYAML 提示）与 `bin/detect-repo-platforms`（git remote 平台探测），并压缩同步日志/本地变量行；运行时回到 27166，未上调 budget、未删断言。
  - `projection.lock` 漂移（wt-fleet-status / wt-status-all / freely 等 truth 变更未 record）：重新 `record`，verify 0 漂移。
  - 复验：comment-root 10/0、runtime-split 16/0、projection-consistency 20/0、install-state-cli 15/0、command-name-contract 10/0、runtime-tdd 21/0（一次单例 flake 后复跑 0 failed）、windows-bootstrap 5 OK；证据 `verification/test-evidence/inbound-develop-repair.log`。
