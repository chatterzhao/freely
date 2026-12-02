# Implementation Decision Note — I-20261202T095732Z-A

- issue_id: I-20261202T095732Z-A

## Implementation Decision Note

- decision: 新增独立只读静态门禁脚本，扫描六类已知跨平台反模式；挂到 pre-commit 与 CI 独立 lane，不进入 CI_CORE。
- why_this: 054157Z/060341Z 的 Windows-only 失败都以小时级全量测试为反馈周期；静态前置检查可在 commit/PR 阶段秒级定位，且不改变运行时与测试判据。
- alternatives_considered: 人工 review checklist（不可机检，必回归）；并入 `bin/test-all` CI_CORE（改变 69 成员名单，违反 S8）。
- boundary_non_goals: 不改运行时实现、不改 CI_CORE、不做真机执行验证、不扫描文档正文。
- residual_risk: 静态规则基于已知反模式，可能漏掉未知模式；为避免误伤合规 OS 分支，规则优先保守（宁漏勿误报），靠 RED→GREEN 用例钉住已确认的六类。
