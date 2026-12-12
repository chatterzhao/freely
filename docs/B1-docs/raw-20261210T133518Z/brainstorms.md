---
b1_id: B1-20261210T133518Z
phase_state: completed
source_raw: raw-20261210T133518Z
source_url: https://github.com/chatterzhao/freely/issues/5344
produced_candidate: C-20261210T133518Z-A
created_at: 2026-12-12
---

# B1_IBM: command manifest 覆盖率

> 结论：**继续**，单一 candidate `C-20261210T133518Z-A`

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族：command manifest / coverage / bin/docs → command_manifest.py、contracts/commands/、test-command-manifest.py。
- 三类分层：设计真源 raw-20261104T080251Z；当前实现 coverage() 枚举 bin 可执行文件；测试面 AT-001 要求 100%。
- 二元决策：**继续**。证据：https://github.com/chatterzhao/freely/issues/5344 与本地实测 `104 != 112`, missing 8 项。
- 判定：bug（manifest 契约未随命令新增同步）。
- 影响面：所有依赖 test-command-manifest.py 的 PR 被预存失败干扰。

### 0.1 全局适配反思（四问）
- Q1 类别：测试契约缺件；Q2 职责边界：manifest 归 contracts/commands，枚举归 command_manifest；Q3 复用判定：沿用 issue-index.yaml scaffold 约定；Q4 反向贡献：补齐的命令后续单独审计。

## 1. 根因分析
- 新增 bin 入口未同步生成 contracts/commands/*.yaml，coverage() 按 bin 可执行文件计数，恒低于 100%。

## 2. 方案评估
- 方案 A（选定）：补 8 份 scaffold manifest，恢复 100%。
- 方案 B：把 docs 从 commands() 枚举中排除。否决——规避真源，降低覆盖率口径。
- 方案 C：放宽 AT-001 断言。否决——放宽门禁，禁止。

## 3. 结论
继续，单一 candidate。验收：coverage 100%、missing=[]、test-command-manifest.py 3/3 OK。
