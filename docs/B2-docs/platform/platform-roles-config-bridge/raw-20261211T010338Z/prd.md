# PRD: platform roles config bridge

- issue_id: I-20261211T010338Z-A

## 目标
让 config.toml 中的角色配置在所有 guarded 生命周期入口生效，intake 不接收代码。

## 非目标
不改 PR gate（已平台中立）；不改 PR 关闭路由（另立 follow-up）；不取消 opt-in。

## 验收
3/3 测试；env 优先；legacy 不变。
