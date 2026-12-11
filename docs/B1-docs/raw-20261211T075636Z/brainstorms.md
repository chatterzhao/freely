# Brainstorms — raw-20261211T075636Z

> 结论：继续，单一 candidate `C-20261211T075636Z-A`。develop-push 在 followthrough=clean 时跳过所有平台一致性检查，导致 intake 平台 develop 长期落后并卡住 wt-create。

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- `Platform divergence detected` → `wt-create:1070` 比较 github/develop 与 origin/develop，不等即拒绝。
- `attempt_status: skipped` → `freely:cmd_develop_push` 在 state=clean 时直接退出。
- `develop branch is inconsistent across platforms` → `freely:22915` 启动门禁同样校验但只报错不修。
- 分层表：门禁（检测）与修复入口（develop-push attempt）分离；修复入口覆盖不全。
- 二元决策: **继续（修 bug）**。证据（原文引用 + 实测证伪）：`freely` 原文「attempt_status: skipped」；实测 pr-merge 后 github/develop 落后 origin 14 commits，运行 `freely develop-push attempt` 输出 `attempt_status: skipped`，wt-create 继续报 Platform divergence detected。证伪结论：若 followthrough 本应 pending，则属另一 bug；但观察到此场景稳定复现于合并后，确属 clean 态漏修。后继：B2 物化 I-20261211T075636Z-A → RED/GREEN → PR 合并 develop。
### 外部锚点
- `wt-create:1069-1074`：平台分叉硬拦截。
- `freely:22915`：启动门禁要求所有远端 develop 一致。
### 判定
**bug**（能力缺口）：clean 态未覆盖纯快进式平台漂移修复。
### 影响面
- `docs/system/workspace/scripts/runtime/freely`（cmd_develop_push 的 clean 分支）。

## 0.1 全局适配反思（四问）
- Q1 类别：runtime 流程能力（双平台 develop 同步）。
- Q2 职责边界：develop-push 是受控推送唯一入口；修复归它，门禁只检测。
- Q3 结构性冲突：无。
- Q4 门禁失配：补 functional 测试钉住收敛，不绕过 wt-create 门禁。

## 1. Brainstorm
- Option A（采用）：clean 态下对互为祖先的平台漂移自动快进并推到落后平台；真分叉不动。
- Option B（否决）：放宽 wt-create 的分叉检查——掩盖真实分叉，危险。

## 2. 收敛与决策
采用 Option A；candidate `C-20261211T075636Z-A` 进入 B2。
