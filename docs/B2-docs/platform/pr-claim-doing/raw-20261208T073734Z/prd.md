# PRD: PR 认领协调（pr_create_with_claim + 适配层参数 + 二次确认）

## Goal

多设备 / 多 agent harness 下，PR 生命周期有明确认领协调：创建 PR 时即持有 doing（Gitee 原子、GitHub 两步 + 二次确认），返回三态唯一持有/他人持有/降级；适配层暴露平台 PR 生命周期参数，消除能力滞后。

## 实现方案

1. `platform-adapter.py` — Gitee `create_pr` 增加可选 `labels: str = ""` 参数，透传 `POST /pulls`；同时透传 `ref_pull_request_numbers` / `prune_source_branch` / `close_related_issue`（按需要，先做 `labels` + `prune_source_branch` + `close_related_issue` 最小集）。
2. `platform-adapter.py` — GitHub `create_pr` 创建后若需要 doing，调用 `add_label`（走 PR 等价 label 端点）；新增 `pr_add_label(pr_number, label)` generic helper（PR 走 `gh pr edit` / issues labels 端点，与 issue 的 `add_label` 区分）。
3. 新增 `pr_create_with_claim(raw_key, branch, base, title, body)`：
   - 调用 `create_pr`（Gitee 带 `labels="doing"`，GitHub 创建后 `add_label("doing")`）；
   - 二次查询该 raw-key 下 doing 的 PR 是否 == 本次创建，返回三态 `acquired | claimed | degraded`；
   - 复用 issue 的本地 ownership 记录（`.freely/doing-claims`）扩展 PR 字段。
4. `pr-create-guarded` 在放出 PR 时调用 `pr_create_with_claim(claim=true)`，据三态决定后续持有或交棒。

## Dev-Loop Handoff

- RED：先落单元测试（三态决策 + 参数透传），未实现时失败。
- dev：改适配层 + 新增 pr_create_with_claim。
- GREEN：单元测试通过 + 既有 PR 流程回归。

## 边界

- 不重做 issue doing（#4835）；不改 Gitee API 通道重构（#5007）；不改合并串行语义（merge-lock）。