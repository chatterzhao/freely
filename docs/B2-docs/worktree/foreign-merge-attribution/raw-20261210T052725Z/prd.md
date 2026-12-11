# PRD: wt-close foreign merge 归因
## Goal
让同一 raw 的并行重复工位可按可恢复、可审计路径收口，同时保留「本分支合并后追加」的零损失保护。
## 方案
has_merge 证明 second parent 祖先；新增 superseded_by_foreign_merge；要求 refs/archive/raw-<key>/<ts> 存档后允许 --discard-unmerged + 理由。
## Dev-Loop Handoff
- 改动面：postmerge_commit_guard.py、wt-close。
- pre-tests：foreign 场景断言 + archive 路径提示。
