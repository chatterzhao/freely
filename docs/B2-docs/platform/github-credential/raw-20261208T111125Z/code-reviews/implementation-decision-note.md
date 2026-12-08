---
issue_id: I-20261208T111125Z-A
issue_path: docs/B2-docs/platform/github-credential/raw-20261208T111125Z/issues/I-20261208T111125Z-A.md
phase_state: completed
---

- issue_id: I-20261208T111125Z-A
- issue_path: docs/B2-docs/platform/github-credential/raw-20261208T111125Z/issues/I-20261208T111125Z-A.md

# Implementation Decision Note

- decision: 保留 `freely_user_env.py`（路径）与 `github_credential.py`（候选链）为唯一真源；在 `platform-adapter.py` 新增 `credentials_doctor()` 统一探测与 BLOCKING 文案，并让 `GitHubHandler.detect_reason` / `GiteeHandler.detect_reason` 共用该文案；新增 `templates/credentials.env.example` 与 `freely credentials-setup` 交互脚本。
- why_this: 用户卡在"token 从哪来、放哪、什么权限、字段叫什么"，而不是 SSH（SSH 只能做 git）。把引导放在用户会遇到的报错点（detect_reason）和一条命令（credentials-setup）上，改动面最小且复用既有候选链。
- alternatives_considered:
  - 只改错误文案不提供脚本：用户仍需手工找路径与字段，不解决 IL0H31 核心诉求。
  - 引入 OAuth 自动授权：超出该 issue 边界，且需要平台应用注册与回调服务。
  - 在 adapter 里另建一套 token 查找顺序：会与 `github_credential._candidates` 形成第二真源，违反单一真源原则。
- boundary_non_goals: 不改 token 存储格式；不打印 token；不引入 OAuth；feedback 失败不回滚语义属独立 issue，本轮不改；"无 gh 时 REST 读回退"由 IL0H6C 跟踪。
- residual_risk: `credentials.env` 文件权限在部分历史环境为 750，`--check` 会提示建议 600，需用户自行执行 `chmod 600`；脚本仅覆盖 bash/PowerShell 引导，未覆盖 GUI 环境。
