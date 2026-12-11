# Brainstorms — raw-20261211T101019Z

## 0. 设计意图审计（先于方案）
关键词：pr-create Step 1b、governance-merge-gate、develop dirty、foreign raw。命中 `pr-create-guarded:179-215`（dirty 时保留本地 ref）与 :265-277（gate range $base..HEAD）。三类分层：当前生效=gate 绑定本地可变 ref；历史局部=raw-20261208T145938Z 的 dirty guard；权威=raw-20261208T050226Z 并发安全。矛盾：两个修复在 dirty+落后场景打架。二元决策：**继续（实现未完成）**，dirty 时改用 origin ref 作 gate 基线。
### 0.1 全局适配四问
Q1 治理元数据/并发安全；Q2 gate 基线真源应是已 fetch 的 origin ref；Q3 无；Q4 不放宽门禁，只换基线与本地 ref 同步路径一致。

## discovery
主仓 develop 假脏 + 本地落后 origin 时，Step 1b 跳过同步，gate 误报 35 个 foreign raw。本会话多次实测该误判。

## research
- 证据 1：`:200-201` dirty guard 输出 `keeping local ref`。
- 证据 2：`:265/271/277` gate range `$base..HEAD` 使用本地 ref。
- 证据 3：7 个被误报 raw 已在 origin/develop（git cat-file YES），本地 HEAD 落后 109 提交。

## decision
判定实现未完成，design_verdict=实现未完成。修法：引入 `_gate_base`，dirty/ff 失败时设为 `refs/remotes/origin/$base`，三处 gate range 改用 `_gate_base`。证据 URL: https://gitee.com/zhaoquan/freely/issues/IL1WMQ 。

Decision: 继续实现（已物化 I-20261211T101019Z-A 并完成）。
