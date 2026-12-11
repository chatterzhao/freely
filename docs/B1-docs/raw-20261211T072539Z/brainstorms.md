# Brainstorms: raw-20261211T072539Z

## 0. 设计意图审计（先于方案）

### 关键词族表（≥3 组）
| 关键词族 | 命中文件 | 分层 |
|---|---|---|
| `FREELY_HOME` | `runtime/owner_lane.py:56`、`worktree/pr-review-guarded:384`、`runtime/freely_config.py:25`、`.freely/config.toml:4` | 当前生效实现 |
| `agent-table.toml` seed | `runtime/bootstrap_contract.py:43`（禁止 copy）、`worktree/wt-create`、`runtime/harness_config.py:162` | 当前权威约束 |
| 路径迁移 | `runtime/project_root_repair.py`、`tests/test-freely-relocation-doctor-e2e.sh` | 当前权威恢复点 |
| FREELY_HOME 语义 | raw-20261210T083136Z（IL1WM9）、raw-20261210T080526Z（IL1W66） | 平台相关 open issue |

### 多份文档与矛盾
一个机制（agent 身份解析 / FREELY_HOME）有多份文档：`owner_lane.py`（权威 claim）、`pr-review-guarded`（自带 fallback）、`bootstrap_contract.py`（禁止 copy 的约束）。矛盾：wt-create seed 只 link agent-table.toml 到旧绝对路径，而 bootstrap_contract 禁止 copy——link 目标迁移后失效，但 copy 又被禁止，导致 worktree 无可用 agent table。

### 平台 open issue 广搜（platform-adapter search-all）
| platform | issue | title | 可证伪断言 | 验证结果 |
|---|---|---|---|---|
| github | #5387 | pr-review 迁移后身份解析 fail-closed | 本 issue 描述的 bug 存在 | 支持（已复现） |
| gitee | IL1WM9 / raw-20261210T083136Z | FREELY_HOME 被 init 写成安装根，语义冲突 | FREELY_HOME 语义有争议 | 未决（相关但不同：那是 init 写入语义，本 issue 是迁移后失效解析） |
| gitee | IL1W66 / raw-20261210T080526Z | wt-adopt-pr ROOT_DIR 混淆安装根/项目根 | ROOT_DIR 解析有同类缺陷 | 未决（相关表现，不同入口） |

### 多 issue 治理三态
- 部分覆盖：IL1WM9、IL1W66 与本 issue 共享"安装根 vs 项目根路径解析"根因，但入口不同（init / wt-adopt-pr / pr-review）。治理动作：保留各自 issue，本 issue 只修 pr-review-guarded 与 owner_lane 的 fallback，边界限于身份解析，不改 init 语义（由 IL1WM9 承接）。

### 二元决策
**继续**：诉求（迁移后 pr-review 身份解析 fail-closed）需要实现修复。方向：FREELY_HOME 路径失效时 fallback 到 PROJECT_ROOT，不复制 agent-table.toml（遵守 single-source-of-truth）。

## 1. 发散
- 方案 A：把 FREELY_HOME 改为相对路径 / 每次动态解析 → 改动大，影响所有 runtime 模块，且与 IL1WM9 语义冲突，scope creep。
- 方案 B：wt-create seed 复制 agent-table.toml 到 worktree → 违反 bootstrap_contract.py:43 的 single-source-of-truth 约束，会产生多份真相，否决。
- 方案 C：身份解析时 FREELY_HOME 失效 fallback 到 PROJECT_ROOT → 最小改动，不破坏单一真源，可复用 owner_lane 的权威解析。采纳。
- 方案 D：用 migration doctor 自动重写 config.toml → 需要改用户配置，侵入性强，且用户目录可能只读，否决。

## 2. 收敛与决策
采纳方案 C。理由：最小、局部、不破坏 agent-table.toml 单一真源；与 IL1WM9/IL1W66 边界清晰；可通过单元测试钉住（FREELY_HOME 指向不存在路径时仍解析出 manager）。

## 3. 证据证伪
- 已复现：pr-review-guarded 在迁移路径的 worktree 中 fail-closed。
- 临时绕过验证：手工 cp agent-table.toml 到 worktree 后解析通过 → 证明根因确为"worktree 无可用 agent table 且 FREELY_HOME fallback 失效"。
