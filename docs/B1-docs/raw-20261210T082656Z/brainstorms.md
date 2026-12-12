# Brainstorms — raw-20261210T082656Z

## 0. 设计意图审计（先于方案）
关键词：validate_project_branch_names、master、remotes/、show-ref。命中 `freely:1285-1320`（分支折叠与 master 提示）。三类分层：当前生效=master 特判提示已由 I-20261208T155929Z-A 落地；历史局部=本 raw 初版未复盘；权威=复盘结论「部分 already-fixed，剩余远端 master 提示缺口」。矛盾：远端独有 master 仍提示必然失败的 `git branch -m`。二元决策：**继续（实现未完成）**，仅修提示，不放宽门禁。
### 0.1 全局适配四问
Q1 CLI UX；Q2 分支真源由 git 拥有；Q3 无；Q4 不改门禁强度，只修提示。

## discovery
Gitee 默认分支 master，远端独有 master 阻断 init 且提示必然失败。仍相关（P1）。

## research
- 证据 1：`freely:1288` sed 折叠所有远端分支名过白名单。
- 证据 2：master 提示块无条件输出 `git -C ... branch -m master main`。
- 证据 3：本会话在 Gitee-primary 仓库复现远端 master 场景。

## decision
判定实现未完成，design_verdict=实现未完成。修法：提示前 `show-ref --verify --quiet refs/heads/master`；本地存在才给 rename 命令，否则说明远端 master 须平台侧处理。证据 URL: https://gitee.com/zhaoquan/freely/issues/IL1WLP 。

Decision: 继续实现（已物化 I 并完成）。
