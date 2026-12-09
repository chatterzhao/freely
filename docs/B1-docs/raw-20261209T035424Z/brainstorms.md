---
b1_id: B1-20261209T035424Z
phase_state: completed
source_raw: raw-20261209T035424Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1JGR
produced_candidate: C-20261209T035424Z-A
created_at: 2026-12-09
---
# B1_IBM: availability-manager SKILL.md references 断链修复

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
关键词族表（搜 docs/ bin/ .freely/）：
- 功能名：`freely-ai-cli-availability-manager` → `docs/system/workspace/skills/freely-ai-cli-availability-manager/SKILL.md`、`skills/README.md`、`skills/skill-map.yaml`
- 机制名：`merged-` 前缀引用 → 4 个实际文件 `references/merged-*.md`（`grep merged-provider-setup` 命中 provider-setup 文件自身）
- 字段名（断链）：`references/provider-setup.md` / `mcp-install.md` / `runtime-policy.md` / `verification-checklist.md` → 命中 `SKILL.md:179-182,201-204` 与 raw issue.md；无其他文件引用
- raw key：`raw-20261209T035424Z` → 双平台副本（gitee IL1JGR / github #5178）

三类分层表：
- 当前生效实现：`SKILL.md` workflow 步骤与 References 清单 + 实际 `references/merged-*.md` 文件｜权重：现状（断链属实）
- 历史局部文档：无独立断链记录，仅 raw issue 手工发现｜权重：仅背景
- 权威恢复点：raw issue 期望（4 处改指 merged-* 真实路径）｜权重：当前真相

矛盾清单：SKILL.md 引用路径（旧名）与磁盘真实文件（merged- 前缀）冲突；删并时改了文件名未同步正文链接。
平台 open issue 广搜：gitee IL1JGR / github #5178 为同一 raw 双副本（OPEN），无重复 owner。治理动作：继续。

### 外部锚点（引用原文，至少两类）
- 既有验收断言：raw issue「上述 4 处引用均可解析到真实文件（test -e 通过）」「grep 旧名不再命中」
- 门禁源码注释：`governance-merge-gate is_governance_only_path` 声明 allowed_paths 单一真源，SKILL.md 不在白名单 → 必须走完整 IBM
- 既有同类实现：`docs/B2-docs/skills/skill-merge-compat/raw-20261111T083905Z`（同类 skill 合并兼容性修复）

判定（五选一）：**bug**——删并改名未同步引用，导致 4 处断链。
与既有断言冲突：无（修复引用不改任何语义）。
影响面：仅 `SKILL.md` 正文 8 行引用路径；不涉及逻辑、门禁、schema。

## 0.1 全局适配反思（四问）
- Q1 类别：治理元数据修复（文档引用完整性）
- Q2 职责边界：与 `skills/skill-merge-compat` 共享「skill 合并后引用一致性」职责；最终判定归文件真实存在性（`test -e`）
- Q3 结构性冲突：若为每个断链建独立 lane 会反设计 → 收敛到单一 raw、单一 candidate
- Q4 门禁失配：SKILL.md 不在 governance-only 白名单，必须走完整 IBM；不绕过，按规范补 B1/B2/RED

## Input
- raw-20261209T035424Z，gitee IL1JGR / github #5178，fix(docs-only)，phase=proposed

## Problem
- SKILL.md 第 179-182 / 201-204 行引用 4 个不存在的 `references/*.md`，真实文件已加 `merged-` 前缀；无任何 lint 校验引用完整性。

## Brainstorm
### Option A: 改指 merged-* 真实路径
将 8 处旧名引用改为 `references/merged-*.md`，`test -e` 全部通过，grep 旧名零命中。
### Option B: 删除已不适用段落
4 段 workflow 仍有留存价值（provider/mcp/policy/verification），删除会丢失指引，不选。
### Option C: 新建不带前缀副本文件
制造双份真源，反设计，不选。

## Decision: Option A

## Candidate
- candidate_id: C-20261209T035424Z-A
- status: promoted
- milestone: M-20261209T035424Z-A
