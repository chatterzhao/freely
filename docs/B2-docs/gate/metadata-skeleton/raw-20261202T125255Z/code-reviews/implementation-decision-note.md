# Implementation Decision Note — I-20261202T125255Z-A

- issue_id: I-20261202T125255Z-A

## Implementation Decision Note

- decision: 新增 `freely meta`（scaffold/check/sync），复用 raw_metadata_contract 作为 frontmatter 真源、issue_create_contract 的投影格式，生成合规骨架并检测/修复漂移。
- why_this: 四次收口反复因手写 frontmatter/body 表/kind/IDN 漂移被门禁拦截；真源已存在，缺的是生成与检查入口。AI 只填实质内容可根除格式漂移。
- alternatives_considered: 写进 review checklist（不可机检）；门禁自动改派生文件（隐藏真实漂移、违反 GOAL §1.1）。
- boundary_non_goals: 不改门禁判定、不改 CI_CORE、不批量重写存量 1700+ 历史文档；默认 check 只看脚手架文档。
- residual_risk: 骨架封面的 workflow_kind 固定为 fix（feature 场景需 AI 改）；scoped check 对存量非规范文档仍会报真实漂移，需人工判断是否修复。
- verification: 回归 13/13；默认 check 1742 文档 0 误报；scoped check 狗粮抓到本工位 real drift 并用 sync 修复；全量 69 ok/0 failed 见 AT-003。
