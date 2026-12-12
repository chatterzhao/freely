# PRD: command manifest 覆盖率

- issue_id: I-20261210T133518Z-A

## 目标
补齐 8 份缺失 manifest，恢复 AT-001 的 100% 覆盖断言。

## 非目标
不修改 command_manifest.py 的覆盖率口径；不放宽 test-command-manifest.py 断言。

## 验收
coverage() 112/112；3/3 OK。
