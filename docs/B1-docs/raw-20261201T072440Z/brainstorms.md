---
b1_id: B1-20261201T072440Z
phase_state: completed
source_raw: raw-20261201T072440Z
source_url: https://gitee.com/zhaoquan/freely/issues/IKZCPA
produced_candidate: C-20261201T072440Z-A
created_at: 2026-12-06
---

# B1_IBM: fix — 生成的 docs/B1-docs/ISSUES.md 未忽略，pr-merge-guarded 收尾误判未提交文件

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - 生成物名 `ISSUES.md` → `bin/issue-index:22`（`INDEX_FILE="$ISSUES_DIR/ISSUES.md"`）；全仓运行时脚本中除此之外无其它写入方。
  - 缓存机制 `.scan-state` / `INDEX_FILE` → `bin/issue-index:21-22`；`.gitignore:59`（`docs/B1-docs/.scan-state`）。
  - 门禁判据 `untracked` / `exclude-standard` / 「工位有未提交的文件」→ `docs/system/workspace/scripts/worktree/pr-merge-guarded:833-848`。
  - 调用点 `issue-index` → 仅 `docs/system/workspace/scripts/bin-inventory.md:34`（命令清单），运行时代码中没有显式调用者。
- 怀疑多份文档: 是——涉及「生成物定义（bin/issue-index）」「跟踪边界（.gitignore）」「合并门禁（pr-merge-guarded）」三类文档，任读一份都不足以判定。
- 三类分层表:
  - 当前生效实现: `bin/issue-index`（写 `docs/B1-docs/ISSUES.md`）；`pr-merge-guarded:833-848`（clean 检查）（权重：现状）。
  - 历史局部文档: 无独立历史版本；issue 正文提到的「未能定位调用点」属于提出时的局部观察，已被本次广搜结论取代（权重：仅背景）。
  - 当前权威恢复点: `.gitignore`（哪些路径属于「不参与 untracked 判定」的跟踪边界真相）；`pr-merge-guarded` clean 检查（合并前不丢工作的最终门禁）（权重：当前真相）。
- 矛盾清单: 无直接互斥矛盾。唯一「说法冲突」是 issue 正文称「未见显式调用者 → 需进一步追调用链」，本次广搜确认仓库内确实无运行时显式调用 `issue-index` 的脚本（仅命令清单提及），因此阻断来自父流程/旧版本或外部触发；结论仍以 .gitignore 兜底，属于收敛而非推诿。
- 二元决策: 继续（方向：把 `docs/B1-docs/ISSUES.md` 纳入生成缓存忽略集合；clean 检查沿用 `git ls-files --others --exclude-standard` 即天然尊重该边界；补回归测试证明「生成 ISSUES.md 不阻断、真实未提交代码仍阻断」）。

### 外部锚点（引用原文，至少两类）:
- 设计文档（生成物定义）: `bin/issue-index`「issue-index: maintain docs/B1-docs/ and docs/B2-docs/ cache index」——ISSUES.md 是脚本维护的缓存，不是用户工作内容。
- 配置约束（跟踪边界先例）: `.gitignore:59`「docs/B1-docs/.scan-state」——同类缓存已被忽略，`ISSUES.md` 遗漏。
- 门禁源码注释/理由: `docs/system/workspace/scripts/worktree/pr-merge-guarded:835`「`_untracked=$(git ls-files --others --exclude-standard ...)`」，以及 841-843「带着未提交的文件合并会导致这些修改丢失」——clean 检查用 `--exclude-standard`，因此被 .gitignore 忽略的生成物本不应进入阻断判定。
- 既有同类实现: `.gitignore` 对 `.scan-state`、`.cache/`、`tmp/` 等生成物的统一忽略策略。
- 判定（五选一，必须给证据）: **实现未完成**——「忽略生成缓存」的设计意图已存在于 .scan-state 先例，但漏掉了 `docs/B1-docs/ISSUES.md` 这一同类生成物；不是设计正确，也不是设计不完整。
- 与既有断言的冲突: 无。补 .gitignore 不会削弱「真实未提交代码阻断」的既有断言，因为 clean 检查用 `--exclude-standard`，只排除被显式声明为生成物的路径。
- 影响面: `.gitignore`（新增一行）；`pr-merge-guarded` clean 检查行为（对真实未提交文件仍阻断）；回归测试（新增生成缓存不阻断用例）。

## 0.1 全局适配反思（四问）
- Q1 类别: 治理元数据修复（生成缓存的跟踪边界）。
- Q2 职责边界: `.gitignore` 拥有「哪些路径属于生成物、不参与 untracked 判定」的最终判定；`pr-merge-guarded` clean 检查只消费该边界（`--exclude-standard`），不重复定义生成物清单。
- Q3 结构性冲突: 无。按字面实现只是声明一个生成缓存路径，不会要求「每个文档一个工位」「每次同步都走 IBM」这类反设计。
- Q4 门禁失配: 现状 clean 检查维度是「任何 untracked 即阻断」，与本轮「生成缓存不算工作内容」的维度存在偏差；但正确修法是经由 .gitignore 修正「跟踪边界模型」，而非放宽门禁——修正后真实未提交代码仍会被阻断。

## Input
- raw issue `raw-20261201T072440Z`（Gitee IKZCPA / GitHub 同步副本），kind=fix，severity=P1。
- 现象：`raw-20261201T042749Z` 分支执行 `freely pr-merge-guarded develop fix/...` 时，收尾「工位有未提交的文件」检查报 `未跟踪的文件 (untracked): docs/B1-docs/ISSUES.md`，导致合并 rc=1，进程结束后文件又消失（运行期瞬时生成）。
- 临时处置：本地 `.git/info/exclude` 忽略该缓存（不改变仓库跟踪内容）。

## Problem
`docs/B1-docs/ISSUES.md` 是 `bin/issue-index` 维护的缓存索引（文件头明示「Script-maintained cache. Do not edit manually.」），却没有进入 `.gitignore`。任何触发索引刷新的步骤都会在工位产生 untracked 文件，与 `pr-merge-guarded` 收尾「任何 untracked 都当作可能丢失的工作」的 clean 检查叠加，造成不可复现的随机合并阻断。

## Brainstorm
### Option A: 仅在 `.gitignore` 增加 `docs/B1-docs/ISSUES.md`
- 优点：最小改动，直接修正跟踪边界；clean 检查用 `--exclude-standard` 自动尊重；真实未提交代码仍阻断。
- 缺点：未解释调用链；但 ISSUES.md 语义上就是生成缓存，忽略它是正确边界声明。
### Option B: 在 `pr-merge-guarded` clean 检查里加「生成缓存白名单」过滤
- 优点：即使未来新增未忽略的生成物也不阻断。
- 缺点：在门禁里硬编码生成物清单，等于第二套真相，容易与 .gitignore 漂移；且会掩盖「生成物未声明」的真实缺陷。
### Option C: 追踪并修复实际触发 `issue-index` 的调用点，使其不在合并路径刷新
- 优点：治本消除运行期生成。
- 缺点：本次广搜确认仓库内无运行时显式调用者，来源不在本仓库可控范围；无法作为唯一修复保证。
### Option D: A + 回归测试（生成缓存不阻断 / 真实未提交仍阻断），并可选在 clean 检查帮助文本中说明生成物应走 .gitignore
- 优点：修边界 + 钉住行为，防止回归；不引入第二套生成物清单。

## Decision: Option D（以 A 为主，辅以回归测试）
- 理由：.gitignore 是生成物跟踪边界的唯一真相，clean 检查用 `--exclude-standard` 天然消费该边界；补一行忽略即可消除误阻断，同时保留真实未提交拦截。回归测试钉住「生成 ISSUES.md 不阻断、真实未提交仍阻断」两条断言，满足 issue 建议的「补测试」。Option B 的门禁白名单引入第二套真相，Option C 不是本仓库可控的治本点，均不采纳。
- 不采纳 B/C 的理由分别记录，避免后续重复讨论。

## Candidate
- candidate_id: C-20261201T072440Z-A
- status: promoted
- milestone: M-20261201T072440Z-A
- design_verdict: 实现未完成
