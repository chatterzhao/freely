# PRD — doing 归属判定

## Goal
无授权不能摘掉别人的 doing；无法判定时默认自己。

## 实现方案
get_session_id 降级链 → claim_ownership_decision → release_doing 门禁 → handoff 改绑。

## Dev-Loop Handoff
- owner: I-20261209T104357Z-A
- RED: 基线无归属门禁
- GREEN: 四场景单测通过
