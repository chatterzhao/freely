# Implementation Decision Note — I-20261201T072440Z-A

- issue_id: I-20261201T072440Z-A

## Implementation Decision Note

- decision: 在 .gitignore 增加 `docs/B1-docs/ISSUES.md`，不改动 pr-merge-guarded 的 clean 判定逻辑；新增三断言回归测试。
- why_this: `.gitignore` 是「哪些路径属于生成物、不参与 untracked 判定」的单一真相；pr-merge-guarded 的 clean 检查已用 `git ls-files --others --exclude-standard`，天然消费该边界。补一行忽略即可消除误阻断，同时保留真实未提交文件的阻断语义，改动面最小。
- alternatives_considered: (1) 在 pr-merge-guarded 里加生成物白名单——否决，会在门禁硬编码第二套真相，易与 .gitignore 漂移；(2) 追踪并修复触发 issue-index 的调用点——本次广搜确认仓库内无运行时显式调用者，来源不在本仓库可控范围，不能作为唯一修复；(3) 仅改 .gitignore 不补测试——否决，issue 明确要求补测试，需钉住「生成不阻断 / 真实仍阻断」两条行为防回归。
- boundary_non_goals: 不追外部触发调用链；不改真实未提交阻断语义；不改 .githooks 或任何门禁绕过。
- residual_risk: 若未来出现其它未忽略的生成缓存，仍可能重现同类误判；届时应统一生成物清单来源（本 raw 的 revisit_trigger 已记录）。

- verdict: pass
