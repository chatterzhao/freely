# Implementation Decision Note: I-20261211T102209Z-A
- issue_id: I-20261211T102209Z-A
- verdict: pass

## decision
- decision: 新增 _db_rpc_socket_for_project，doctor 报 db_rpc_socket ready/MISSING；身份失败按 socket 缺失给出 daemon 启动指引。

## why_this
- why_this: harness-status 全绿但委派不可用，原指引误导到 slot 配置。

## alternatives_considered
- alternatives_considered: 改 ACP 回退行为（越界，否决）；只改 doctor（身份失败仍误导，否决）；复用 socket 真源双处诊断（采纳）。

## boundary_non_goals
- boundary_non_goals: 不改 ACP 回退与门禁；不改 agent_working RPC 协议。

## residual_risk
- residual_risk: socket 存在但 daemon 假死仍报 ready；属既有 daemon 健康语义，不在本 raw scope。
