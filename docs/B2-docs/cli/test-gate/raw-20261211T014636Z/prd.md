# PRD — I-20261211T014636Z-A

## 问题

并发合并时远端 develop 在 issue-sync + gate 期间被推进，`git push develop` 变成非快进，被 pre-push hook 误判为 force push，留下本地悬空 merge commit。

## 验收

- AT-001：复合命令 `bash -c 'true && true'` 经 `--` 传入后，rc=0 且 evidence 写入。
- AT-002：含空格参数作为单个 argv 保留。

## 非目标

不改 evidence 签名契约；不改 `--command` 既有行为。
