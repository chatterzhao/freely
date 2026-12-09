# PRD: 治理文档与能力真源对齐

- issue_id: I-20261209T032410Z-A

## Goal

治理文档（AGENTS.example、ibm-framework）与能力索引（project-docs）回指其真源，并让 parity / 链接测试能钉住该不变式。

## 模块

1. **AGENTS parity**：根 `AGENTS.md` 与 `docs/system/workspace/AGENTS.md.example` 逐字一致。
2. **仓库分层去重 + 登记**：AGENTS.md 能力目录清单去重 `docs/B2-docs/`，并新增 `docs/project-docs/`。
3. **ibm-framework 物化目录修正**：I-* 物化目录唯一指向 `docs/B2-docs/`。
4. **project-docs 链接与登记**：README 相对链接可解析；AGENTS/README/CONSTITUTION 三分层可检索 project-docs。
5. **测试补强**：`test-example-runtime-parity.py --check agents` 逐字一致断言；`test-project-docs.py` 链接解析 + 登记检索断言。

## 边界

- 不改门禁判据、runtime、契约、hook；docs-only。