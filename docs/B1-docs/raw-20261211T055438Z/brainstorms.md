# Brainstorms: raw-20261211T055438Z

## 0. 设计意图审计（先于方案）

- 外部锚点：`merge_lane.py` 要求 `stop_after=pr_create` 的接管走 `wt-adopt-pr --take-over --reason`；`contracts/commands/wt-adopt-pr.yaml` 仍是 scaffolded；`test-wt-adopt-pr.py` 9 个用例全为源码字符串断言。
- 判定：**实现偏差 + 实现未完成**。设计意图（接手 = 复现别人开发工位并从 pr-create 之后继续）正确，现有实现把它错建成「按 issue 新建工位 + 硬重置」，既过不了门禁也接不上原 PR。
- 冲突：与 `ensure_pr` / `pr-merge-guarded` 的 head-ref==branch 身份契约冲突，必须改实现，不改门禁。
- 影响面：`wt-adopt-pr`、`platform-adapter`（PR 读取 + remote 解析）、契约、契约测试。
- 全局适配四问：Q1 流程能力；Q2 与 platform-adapter / wt-create 共享职责，平台 API 由 adapter 独占，工位 seeding 复用同源逻辑；Q3 无反设计（不要求每文档一工位）；Q4 门禁测的是路径/身份，本改动必须让本地分支名==PR head ref 才一致。
- Decision: 继续（实现偏差 + 实现未完成），后继 PR：https://github.com/chatterzhao/freely/pull/5380 （gitee https://gitee.com/zhaoquan/freely/pulls/346）；证伪依据：`ensure_pr` 按 head ref==branch 匹配 PR，分支名不同必然产生第二 PR（已由行为测试 RED 9 failures 证实）。

## 发散→收敛

- 方案 A（选）：以 PR 为真源，原名拉取 head 分支建 dev 工位；平台访问一律经 adapter；从 pr-review 接续。
- 方案 B（否）：保留 wt-create + `-adopt` 新分支，靠 `git branch -m` 事后改名 → 仍会在门禁与审计上留下身份歧义。
- 方案 C（否）：让 pr-create-guarded 接受重复证据 → 放宽门禁，违反铁律。

## 决策

选 A。继续（candidate promoted）。
