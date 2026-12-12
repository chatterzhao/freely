# PRD: I-20261211T080723Z-A

## 背景
适配层角色解析只读 os.environ，调用方未导出 → 退化为 legacy，intake 阻塞生命周期。
## 目标
统一角色判据真源：config.toml 为基线、env 显式覆盖；全部消费点一致。
## 非目标
不改角色语义、不放宽门禁、primary 不可用仍 fail-closed。
## 验收
见 verification/pre-tests.md AT-001。
