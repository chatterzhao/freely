# PRD: PR gate unknown

- issue_id: I-20261210T135411Z-A

## 目标
intake 不可达时 PR gate 记债继续，唯一硬阻断是确认无 PR(exit2)。

## 非目标
不放宽 --no-verify 等禁令；不改 adapter 退出码契约。

## 验收
3/3 测试通过。
