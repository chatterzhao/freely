# Brainstorms — raw-20261211T080613Z

> 结论：继续，单一 candidate `C-20261211T080613Z-A`。前驱 raw-20261211T075636Z 的修复被 git rev-parse 尾部 CR 击穿，需对 SHA 清洗。

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- `merge-base --is-ancestor` / `Not a valid object name` → 实测 `git rev-parse` 输出带尾部 CR（40 位 SHA 变 41 字符）。
- `develop_push_followthrough_platform_sync` → cmd_develop_push clean 态收敛块（前驱修复）。
- 二元决策: **继续（修 bug）**。证据（原文引用 + 实测证伪）：实测 `printf '%s' "$(git rev-parse refs/remotes/github/develop)" | od -c` 末字节为 ``；前驱修复后 `freely develop-push attempt` 仍 `attempt_status: skipped`、远端不收敛。证伪结论：若 SHAs 无 CR 则前驱修复有效（functional 测试已绿），故确属环境 CR 击穿，不是收敛逻辑本身错误。后继：B2 物化 I-20261211T080613Z-A → RED/GREEN → PR 合并 develop。
### 外部锚点
- `freely:cmd_develop_push` clean 态收敛块。
- `git rev-parse` 实测 41 字符输出（尾部 CR）。
### 判定
**bug**（环境适配缺口）：SHA 未清洗导致祖先判定误判为真分叉。
### 影响面
- `docs/system/workspace/scripts/runtime/freely`（clean 态收敛块的三处 rev-parse）。

## 0.1 全局适配反思（四问）
- Q1 类别：runtime 能力（双平台同步的环境鲁棒性）。
- Q2 职责边界：仍是 develop-push 受控入口。
- Q3/Q4：无结构性冲突；补 functional CR mock 测试，不绕过门禁。

## 1. Brainstorm
- Option A（采用）：对 rev-parse 结果 `tr -d '
'`。
- Option B（否决）：在 merge-base 前用 `${sha:0:40}` 截断——脆弱，不通用。

## 2. 收敛与决策
采用 Option A；candidate `C-20261211T080613Z-A` 进入 B2。
