---
b1_id: B1-20261104T080305Z
phase_state: completed
source_raw: raw-20261104T080305Z
source_url: https://gitee.com/zhaoquan/freely/issues/IKSWCL
produced_candidate: C-20261104T080305Z-A
created_at: 2026-11-04
---
# B1_IBM: 降低产物语料规模对 schema 变更的放大成本

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
关键词族表：
- 命令名：`docs migrate` / `migrate --field` → 无现成通用命令（grep 零命中）
- 机制名：`schema validate` / `doc-schema` → `docs/system/workspace/scripts/quality/doc_schema.py`、`docs_validate.py`
- 批量迁移：`batch.*migration` → `tests/unit/t-batch3-migration-01.sh`、`test-batch3-migration.py`（一次性脚本）
- 相关 raw：raw-20261104T080305Z 及历史迁移 raw（批量 phase_state 收尾）

三类分层表：
- 当前生效实现：`doc_schema.py` + `docs_validate.py`（schema 定义与单文件校验）；`bin/freely meta scaffold/check/sync`（骨架生成与漂移检查）｜权重：现状
- 历史局部文档：批量迁移测试（t-batch3-migration-01.sh）是一次性脚本，非通用框架｜权重：仅背景
- 权威恢复点：issue.md 修复方案（通用 migrate 命令 + 坏数据扫描）｜权重：当前真相

矛盾清单：现有校验是"单文件/meta 漂移"，issue 要求"批量迁移 + 全量扫描"——维度不同，非冲突而是缺口。历史一次性迁移脚本证明需求真实存在。

平台 open issue 广搜：gitee IKSWCL / github #4180 为同一 raw 双副本（OPEN）；无重复 owner。治理动作：继续。

### 外部锚点
- 既有同类实现：`doc_schema.py` / `docs_validate.py`（schema 单一真源）
- 门禁源码注释：`bin/freely meta`「single owner for scaffold/check/sync…Hand-writing these caused repeated drift」
- 既有测试：`test-batch3-migration.py`（一次性批量迁移的先例）
- 配置约束：migrate 不得绕过 schema gate，必须复用 doc_schema

判定（五选一）：**实现不完整**——有 schema 校验与一次性迁移脚本，但无通用 migrate 命令（dry-run/分批/回滚）与坏数据全量扫描。
与既有断言冲突：无（补齐维度，不改既有 gate）。
影响面：新增 `freely docs migrate` / `freely docs scan` 命令，复用 doc_schema 校验。

## 0.1 全局适配反思（四问）
- Q1 类别：流程能力（批量治理工具）
- Q2 职责边界：与 `bin/freely meta`、doc_schema 共享职责；最终判定仍归 doc_schema（migrate 只是批量应用）
- Q3 结构性冲突：若"每个字段变更都写独立迁移脚本"会反设计 → 改为通用命令
- Q4 门禁失配：现有 gate 测单文件，本轮测批量 → 补扫描维度，不绕过 gate

## Input
- raw-20261104T080305Z，gitee IKSWCL / github #4180，refactor，phase=proposed

## Problem
- schema 变更成本随 799 issue/998 candidates/464 pre-tests 线性放大，无通用迁移与批量校验

## Brainstorm
### Option A: 通用 docs migrate + docs scan
新增命令，dry-run 优先、幂等、可回滚、分批；scan 全量校验输出不合规清单。复用 doc_schema。
### Option B: 只加扫描不加迁移
不满足"支持迁移"验收。
### Option C: 每次变更写专用脚本
反设计，被 issue 明确否定。

## Decision: Option A

## Candidate
- candidate_id: C-20261104T080305Z-A
- status: promoted
- milestone: M-20261104T080305Z-A
