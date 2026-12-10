# Tasks: I-20261210T120211Z-A

| id | 任务 | 依赖 | 验收 |
|----|------|------|------|
| A1 | 新增 `project_root_repair.py`：判定 + upsert + 审计 | — | AT-001 |
| A2 | 单测 `tests/test_project_root_relocation_repair.py` 覆盖三分支 | A1 | AT-001/AT-003 |
| A3 | `load_config()` 接入 helper + 重新 source + 失败文案 | A1 | AT-002 |
| A4 | 端到端脚本 `test-freely-relocation-doctor-e2e.sh` | A3 | AT-002 |
| A5 | pre-tests 更新 RED/GREEN 证据，写 Implementation Decision Note | A2,A4 | 全绿 |

## 执行顺序

RED（A2 在 A1 前跑出失败基线）→ A1 → A3 → A4 → GREEN（A2/A4 全绿）→ A5 → commit。
