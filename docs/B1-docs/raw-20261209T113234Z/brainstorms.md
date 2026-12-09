# Brainstorms — raw-20261209T113234Z

> 结论：**继续**，单一 candidate `C-20261209T113234Z-A`

## 0. 设计意图审计
- 关键词广搜：`update-ref refs/heads/develop` 命中 pr-create-guarded:173 / wt-close:1759 / pr-merge-guarded:894；`_checked_out` 正确判据命中 wt-create:1069；「假脏」命中 raw-20261208T095516Z（IL1DX3，已 closed）。
- 三类分层：权威判据 = wt-create 的「主管工位 checkout 分支」；历史局部 = IL1DX3 只修了 pr-merge；当前缺口 = 其余三处仍按「当前工位分支」判断。
- 矛盾清单：pr-create 在 fix 工位运行时 `_current_branch != develop` → 永远走 update-ref → 移动主管工位 checkout 的 develop → ref 前进但 index 停留 → 假脏。
- 二元决策：**继续**。证据：gitee IL1PCN（https://gitee.com/zhaoquan/freely/issues/IL1PCN）实测 HEAD=`f2643d5d4`、index=`9977fd47` 与父提交树一致；github 镜像同 claim；「IL1DX3 已彻底修复」被**证伪**（另有 3 处散落）。
- Q1 开发治理修复；Q2 与 IL1DX3 共享职责，补齐同类判据；Q3 无反设计；Q4 门禁测分支可写性，补静态测试钉住判据。
- 治理动作：继续，三处统一用「主管工位 checkout 分支」判据，checked-out 时走 ff-only merge。

## 1. 决策
方案 A（采用）：三处均解析 primary worktree 的 checked-out 分支，命中则 `git -C <primary> merge --ff-only`，否则仍用 update-ref。
方案 B（否决）：全局禁用 update-ref — 破坏非 checkout 场景的受控同步。
方案 C（否决）：沿用当前分支判据 — 继续假脏。
