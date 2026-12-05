# PRD — Freely 自举收口一致性

## Goal

把三个已证实的自举缺口收敛到单一真源与可审计命令：linked 元数据生成、post-promotion superseded 收口、残留工位清理。

## 问题

1. `freely meta scaffold` 只有 `raw|idn|review|pretests`，linked I-* 仍手写；`meta_scaffold.LEGAL_PHASE["linked"]` 与 gate 的 `LEGAL_LINKED_PHASE` 不同，B2 skill 又同时教 YAML 与 bullet。
2. promote 后实现被取代时没有受支持的 supercede 路径；093053Z 被误记为 absorbed/completed，milestone 进入 completed_issues。
3. `wt-close` 只按分支发现工位；分支和注册消失后，只剩 tooling 生成物的目录无法清理。

## 实现方案

### A. linked 元数据脚手架

- `raw_metadata_contract.py` 导出 `LINKED_PHASES`。
- `governance-merge-gate` 与 `meta_scaffold.py` 复用该常量。
- `meta_scaffold.py` 新增 `scaffold_linked()` 与 CLI 参数：`--issue/--title/--milestone/--raw-key/--source-candidate/--pre-tests-path/--verification-dir`。
- B2 skill 删除 bullet 推荐与旧 YAML 示例，保留唯一 YAML 模板并指向 scaffold。

### B. superseded 收口

- `transition("dropped")` 允许 `proposed|absorbed`；absorbed→dropped 清空吸收指针。
- `LINKED_PHASES` 增加 `dropped`；gate 对被触碰的 dropped linked 要求 `closeout_note`。
- gate 的 dropped-code 检查只对本分支 raw key 生效；capability owner 检查跳过 dropped。
- 修正 093053Z raw、I-*、milestone。

### C. 残留工位清理

- 新增 `scripts/worktree/orphan_prune.py`：发现 `<worktrees-root>/*raw-<key>*`，分类 registered / has-git / business-files / orphan。
- `wt-close --prune-orphan-dir [--force --reason]`：默认 dry-run，只删除通过校验的 orphan。
- 测试覆盖 dry-run、成功删除、四类拒绝；实际清理现存残留。

## Dev-Loop Handoff

- 先写/扩展测试并确认 RED。
- 实施顺序：`raw_metadata_contract` → gate → `meta_scaffold` → B2 skill → `orphan_prune` → `wt-close`。
- 验证：三个测试脚本 + `bash bin/freely meta check --raw-key 20261204T105048Z` + `pr-create-guarded` dry-run。

## 非目标

- 不批量改写 ~1700 个历史 B1/B2 文档。
- 不新增 `superseded` 状态或 `freely wt-prune` 命令。
- 不改变 dropped 禁止携带实现代码的语义。
