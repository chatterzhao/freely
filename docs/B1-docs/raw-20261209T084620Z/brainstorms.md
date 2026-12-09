---
b1_id: B1-20261209T084620Z
phase_state: completed
source_raw: raw-20261209T084620Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1NPO
produced_candidate: C-20261209T084620Z-A
created_at: 2026-12-09
---

# B1_IBM: doc_schema 解析 YAML 块序列

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族（搜 docs/ bin/ .freely/）:
  - 机制/函数：`load_schema` / `doc_schema` / `values` → `docs/system/workspace/scripts/quality/doc_schema.py`。
  - 字段/门禁：`adequacy_required_fields` / `ADEQUACY_REQUIRED_FIELDS` / `evidence_plan_missing` / `pretests-gate` → `contracts/doc-schema/pre-tests.yaml`、`docs/system/workspace/scripts/quality/pretests-gate`。
  - 命令/契约：`docs_validate` / `governance-merge-gate` / `bin/pretests-gate` → `docs/system/workspace/scripts/quality/`、`governance-merge-gate:2147-2179`。
  - raw key：raw-20261209T084620Z（本条）。
- 怀疑多份文档：schema 定义（contracts/doc-schema/*.yaml）、解析器（doc_schema.py）、消费端（pretests-gate 硬编码常量）三份；只读消费端会被硬编码常量掩盖症状。
- 三类分层表:
  - 当前生效实现：`doc_schema.py:12 load_schema`（行内数组分支 + `- ` 追加分支）；`pretests-gate` 从 schema 派生 adequacy 字段。
  - 历史局部文档：`pretests-gate` 中同名硬编码常量（掩盖症状，不能当现状）。
  - 当前权威恢复点：raw 验收「块序列应解析为列表；行内数组不变；pretests-gate 对有/无 adequacy 字段的 pre-tests 分别正确返回 0 / evidence_plan_missing」。
- 矛盾清单：schema 用块序列声明 4 个键，解析器遇到空值写 `""`，后续 `- item` 分支因 `isinstance(str, list)=False` 全丢弃；消费端硬编码同名常量使缺陷长期不可见。
- 二元决策：**继续**。方向：key 行无行内值时初始化空列表；保留行内数组行为。

### 外部锚点（引用原文，至少两类）
- 契约原文：`contracts/doc-schema/pre-tests.yaml`「`adequacy_required_fields:` 后接 `- surface_kind` / `- target_lane` / `- promotion_gate`」。
- 门禁源码注释/理由：`pretests-gate`「`ADEQUACY_REQUIRED_FIELDS = tuple(_SCHEMA["adequacy_required_fields"])`」——消费端信任 schema，必须解析正确。
- 既有验收测试：`docs/system/workspace/scripts/tests/test-doc-schema.py` 4 个用例（AT001..004），新增块序列断言不得回归。
- 实测证据：raw 给出 `load_schema('pre-tests').get('adequacy_required_fields')` 返回 `''`。

- 判定：**实现偏差**（解析器未覆盖块序列语法）。
- 与既有断言的冲突：无；修复使门禁从「恒失败」恢复真实判定。
- 影响面：`doc_schema.py` + `test-doc-schema.py` + 间接恢复 `pretests-gate` adequacy 路径。

## 0.1 全局适配反思（四问）
- Q1 类别：流程能力（schema 解析 → 门禁充分性判定）。
- Q2 职责边界：schema 契约归 contracts；解析归 doc_schema；门禁只消费、不改判据。
- Q3 结构性冲突：无反设计；解析器纯函数。
- Q4 门禁失配：门禁测字段存在性，本轮修的是 schema 值维度；用单测钉住列表值，不放宽门禁。

## Input
- raw-20261209T084620Z（IL1NPO / #5198），P0。`load_schema()` 丢弃 YAML 块序列，导致 adequacy v2 门禁全量失效并阻断 test-pre-merge → develop 晋级。

## Problem
空值 key 行写 `""`，后续 block sequence 项因类型检查被丢弃 → 4 个键变空字符串 → `pretests-gate --require-adequacy` 恒报 `evidence_plan_missing`。

## Brainstorm
### Option A: 在 pretests-gate 继续硬编码常量
- 掩盖 schema 解析缺陷，第二套语义 → 否。
### Option B: 解析器对空值 key 初始化 []
- 单点修复，行内数组不变，可单测。选 B。

## Decision: Option B
- 理由：契约是 schema 真源；解析器补齐块序列语法即可，不改消费端。

## Candidate
- C-20261209T084620Z-A（promoted，M-20261209T084620Z-A）
