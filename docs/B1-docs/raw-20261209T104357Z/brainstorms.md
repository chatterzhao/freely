# Brainstorms — raw-20261209T104357Z

> 结论：**继续**，单一 candidate `C-20261209T104357Z-A`

## 0. 设计意图审计
- 关键词广搜：`release_doing` / `claim_ownership_decision` / `get_session_id` 命中 platform-adapter.py；`doing-claims` 命中 .freely/doing-claims；误导语「当残留 release-doing」命中 wt-create。
- 三类分层：权威 = 平台 doing 标签（跨设备）+ 本地 claims（同机辅助）；缺口 = release_doing 无归属校验，wt_claim_decision 只取两个 env session。
- 矛盾清单：无本地记录时无法区分「自己的残留」和「别人的占用」，却统一引导 release-doing → 误抢。
- 二元决策：**继续**。证据：gitee IL1P0C（https://gitee.com/zhaoquan/freely/issues/IL1P0C）列出可复现场景与边界；github 镜像同 claim；「现有 release-doing 足够安全」被**证伪**（无校验）。
- Q1 开发治理修复；Q2 与 claim_doing 共享 claim 语义；Q3 无反设计；Q4 门禁测标签状态，补单测钉住归属判定。
- 治理动作：继续，归属判定 + 显式授权，不放宽门禁。

## 1. 决策
方案 A（采用）：get_session_id 降级链 + claim_ownership_decision + release_doing 归属门禁（需 --human-authorized --reason）。
方案 B（否决）：仅改误导语——不解决实际可抢问题。
方案 C（否决）：用设备字段判归属——raw 边界明确 device 仅信息。
