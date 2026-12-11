# PRD — I-20261211T014924Z-A

## 问题

`freely pr-merge-push-race run -- <cmd...>` 的 argv 被 `$*` 扁平化，复合命令挂起，machine evidence 不更新。

## 验收

- AT-001：复合命令 `bash -c 'true && true'` 经 `--` 传入后，rc=0 且 evidence 写入。
- AT-002：含空格参数作为单个 argv 保留。

## 非目标

不改 evidence 签名契约；不改 `--command` 既有行为。
