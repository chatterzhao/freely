# PRD: doing label API

- issue_id: I-20261211T073616Z-A

## 目标
补齐 doing 标签的时间可观测、接管刷新与 doing_since 生产者，让多 agent 认领可判定「是否已被他人接手」。

## 非目标
- 不改现有 claim lease 语义；不做孤儿 doing 回收；不做 PR 标签写入抽象（另立 raw）。

## 验收标准
1. doing_label_events / read_doing_time / takeover_plan / doing_since 四判据 4/4 GREEN。
2. CLI doing-api / doing-since 与 freely-doing api/since 可用。
3. 读失败一律 degraded（has_doing=None）。
