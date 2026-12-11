---
issue_id: I-20261210T123321Z-A
phase_state: completed
---

# PRD: feedback 出站写遵循平台能力角色

## 问题

`freely feedback` 在 primary=gitee / intake=github 配置下仍双平台创建 issue，raw replica 对账失败。

## 用户故事

作为 freely 的自治 owner，我希望新 raw issue 只落到 primary，intake 仅作入口，以便双平台事实不漂移。

## 功能需求

1. FEAT-1: `cmd_feedback` create 分支在 adapter 调用前调用 `source_config "$SELF_ROOT"`。
2. FEAT-2: `_primary_platform` 优先取 `FREELY_PRIMARY_PLATFORM`，缺省回退 configured 首项。
3. NFR-1: 未配置角色时行为不变（legacy）。
4. NFR-2: 跨平台（纯 bash + env），符合 CROSS_PLATFORM_CONTRACT。

## 验收标准

AT-001/AT-002/AT-003/AT-004 全部 GREEN；`freely check-cross-platform` 通过。
