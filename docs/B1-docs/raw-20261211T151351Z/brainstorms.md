# Brainstorms — raw-20261211T151351Z

## 0. 设计意图审计（先于方案）
关键词：`pr-review-guarded`、`_wt_path`、`review-diff.txt`、`show-ref`。命中 `scripts/worktree/pr-review-guarded:189-193`（工位缺失回退 ROOT_DIR）、:511-512（diff 错误被吞）。三类分层：当前生效=无自检；权威恢复点=raw-20261211T142546Z 环境还原原语（边界外）。矛盾：无工位时仍继续 review。二元决策：**继续（实现未完成）**，本轮做 fail-closed 子集：分支存在 / 工位非主仓 / diff 非空。
### 0.1 全局适配四问
Q1 流程能力；Q2 分支与工位真源由 git 拥有；Q3 无结构性冲突；Q4 不降门禁——补强 fail-closed。

## discovery
换设备 review 时环境缺失被静默降级，空 diff 可能出 pass。仍相关。

## research
- 证据 1：:193 `_wt_path="${_wt_path:-$ROOT_DIR}"`。
- 证据 2：:512 `git diff ... || true` 吞错，空 diff 进 prompt。
- 证据 3：本会话实测 pr-review 在 ACP 不可用时 fallback 正常，但工位自检仍缺。

## decision
判定实现未完成，design_verdict=实现未完成。修法：入口校验 `show-ref --verify` 与 `_wt_path != ROOT_DIR`；diff 为空即阻断。证据 URL: https://gitee.com/zhaoquan/freely/issues/IL297B 。

Decision: 继续实现（fail-closed 子集，已物化 I 并完成）。
