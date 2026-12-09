# Implementation Decision Note

- issue_id: I-20261130T150738Z-A
- issue_path: docs/B2-docs/runtime/package-bootstrap-guidance/raw-20261130T150738Z/issues/I-20261130T150738Z-A.md

## Implementation Decision Note

- decision: 在 freely-package 的 allowlist 复制循环里，对已知的、由 runtime 生成的 gitignored 引导文件（当前仅 .freely/tool-boundary-bootstrap.md）缺失时生成占位并告警；其它未知缺失仍 fail-closed abort。
- why_this: 该文件 gitignored 且只在 set-tool/init 生成，allowlist 又强制要求存在，导致未 init 机器打包与 install-state refresh 必失败且无指引。补齐占位可让打包可靠通过并给出指引，同时不复制 runtime 的真实生成逻辑。
- alternatives_considered: 删除 allowlist 条目会改变打包产物契约；仅改报错文案仍阻断打包与安装态刷新，不满足 issue 的「可靠存在」。
- boundary_non_goals: 不实现第二套 bootstrap 生成器；不改 allowlist / seed 契约 / .githooks / runtime 生成器。
- residual_risk: 产物中该文件为占位版；真实机器 init 时会重写，且占位文件自带指引，可接受。
