# PRD: I-20261211T100443Z-A

- issue: I-20261211T100443Z-A
- raw: raw-20261211T100443Z (P1)
- milestone: M-20261211T100443Z-A

## Problem
ACP bridge 在握手不可达时无确定性的快速失败：initialize 请求无响应会让 `start` 长时间挂起，异常路径不清场子进程/pid/socket；同时 harness-status 仅凭 tool-registry 声明报 `satisfied=true`，与 dogfood 实测「opencode/hwcloud 握手挂起」矛盾，导致 pr-review-guarded 误以为有独立 reviewer 而后退回人工，且无交接记录。

## Goals
1. 握手在可配置硬超时内 fail-closed，零孤儿进程/零残留 pid/socket，带诊断码。
2. 能力声明（harness-status）如实反映握手可达性，opencode/hwdevspace 降级 unsupported。
3. 不可用→owner lane 的切换可观测（结构化交接记录）。
4. 有可复现的 RED→GREEN 回归测试。

## Non-goals
- 适配 opencode/hwcloud 的真实 ACP 协议（延后，待协议稳定）。

## Design
见 `issues/I-20261211T100443Z-A.md` 的「实现范围」，`brainstorms/b-I-20261211T100443Z-A.md` 的方案评估。
