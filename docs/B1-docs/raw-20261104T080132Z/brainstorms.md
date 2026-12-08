---
b1_id: B1-20261104T080132Z
phase_state: completed
source_raw: raw-20261104T080132Z
produced_candidate: C-20261104T080132Z-A
created_at: 2026-11-04
---
# B1_IBM: session 状态机原子写与恢复

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表：
  - 机制名/字段名：`write_workcell_state`、`write_session_state`、`session-state.env`、`LAST_STATE_UPDATED_AT` → `runtime/freely:8763,15239`
  - 原子写/锁：`mktemp`, `os.replace`, `tmp+rename`, `schema_version`, `writer_pid` → `quality/test-evidence.py:100`, `quality/install_state.py:190`, `lifecycle/sync-debt.py:52`
  - 相关 raw key：`20261104T080132Z`、`cooldown-state.env`、`meta.env` → raw issue、runtime/freely:497,2698
- 怀疑多份文档：是——同一仓库已有多种原子写实现（Python os.replace、shell mv -f），但 runtime shell 状态写未统一复用。
- 三类分层表：
  - 当前生效实现：`write_session_state`（mktemp + mv，已原子）、`write_workcell_state`（裸 cat >，未原子）（权重：现状）
  - 当前权威恢复点：`quality/test-evidence.py:_atomic_env`（tmp + os.replace + 版本字段）（权重：可复用模式）
  - 历史局部：raw issue 中 `runtime/freely:14992-15039` 行号已漂移（权重：仅背景）
- 矛盾清单：raw 称「所有状态写无原子性」，但 `write_session_state` 已是 mktemp+mv；需按现状收窄 scope 到未原子的写点。
- 平台 open issue 广搜：gitee/github 各返回本 issue 自身；github 读取曾 unknown（记 sync debt，不判无命中）。
- 二元决策：继续——收敛到「workcell-state 等裸写点复用原子写 + 版本/写入者字段 + corrupt 检测」。
- 外部证据：https://github.com/chatterzhao/freely/issues/4171（本 issue 平台副本，原文断言「状态写入无 tmp+rename，崩溃可能留半写文件」）；可证伪断言「所有写点均未原子化」已被 write_session_state 的 mktemp+mv 推翻，故 scope 收窄至未覆盖写点。

### 外部锚点（引用原文）
- 门禁源码：`quality/test-evidence.py:100` `def _atomic_env(path, values)` + `:109` `os.replace(tmp, path)`；`quality/install_state.py:190`「os.replace over a symlink is atomic: readers see either the old or the new」。
- 设计文档：`docs/LAWS.md`「merge/promotion/release 前执行 ./bin/wt-status-all，结果全 CLEAN」。
- 既有同类实现：`write_session_state` 的 `tmp_state_file="$(mktemp ...)"` + `mv "$tmp_state_file" "$state_file"`。
- 判定（五选一）：**实现不完整**——原子写能力已存在，但只覆盖部分状态写点。
- 与既有断言的冲突：无；不改既有 env 读取契约。
- 影响面：`runtime/freely` 状态写函数、读侧 corrupt 判定、新增回归测试。

## 0.1 全局适配反思（四问）
- Q1 类别：流程能力（状态写入可靠性）。
- Q2 职责边界：runtime 拥有状态写判据；quality 的 `_atomic_env` 是 Python 侧参考，不重复实现。
- Q3 结构性冲突：按字面「所有 env 统一 schema」会要求改全部历史文件，反设计 → 收窄到 runtime 主状态写点。
- Q4 门禁失配：无门禁测「写入原子性」，新增测试覆盖，不放宽既有门禁。

## Input / Problem / Brainstorm / Decision
- Input：raw-20261104T080132Z（P2）。
- Problem：`write_workcell_state` 裸 `cat >` 写状态，崩溃可留半写文件；缺 schema_version/writer_pid/updated_at；读侧无 corrupt 判定。
- Option A：新增 shell `atomic_write_env` 复用 mktemp+mv，统一写点（选）。
- Option B：全部改 SQLite 单写者（影响面大，否决）。
- Option C：仅加 fsync（不解决半写可见性，否决）。
- Decision: Option A + 读侧 corrupt 显式判定。
## Candidate
- candidate_id: C-20261104T080132Z-A
- status: promoted
- milestone: M-20261104T080132Z-A
