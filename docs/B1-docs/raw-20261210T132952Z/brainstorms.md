# Brainstorms — raw-20261210T132952Z
> 结论：继续，单一 candidate `C-20261210T132952Z-A`。git 文件模式错误导致命令不可用。
## 0. 设计意图审计
### B0 前置
- bin/freely:86 exec bin/commands；git ls-tree 显示 100644。
- 二元决策: **继续（修 bug）**。证据：干净 clone 下 `freely commands` exit 126 Permission denied；git 模式 100644。证伪结论：工作区 chmod 不够（core.filemode=false 环境需 update-index --chmod）；必须改 git 索引模式。后继：fix 工位改模式 → RED/GREEN → PR。
### 锚点
- bin/freely 的 exec 调用；git tree mode。
### 判定
**bug**（文件模式错误）。
### 影响面
- bin/commands 的 git 模式。
## 1. Brainstorm
- Option A（采用）：git 模式改 100755。
- Option B（否决）：调用方改用 bash——掩盖仓库元数据错误。
## 2. 收敛
采用 Option A；candidate `C-20261210T132952Z-A` 进入 B2。
