# Implementation Decision Note: I-20261209T080723Z-A

## Decision

按 registry `permission.mechanism` 判定 `session/set_mode`；删除 `bridge_socket_suffix`；未传机制时回退 binary 名判定。

## Why this

配置声明与消费端断裂是本 issue 根因；qoder 实测需要该 RPC。声明式判定让自定义 ACP 零源码接入，符合项目目标。

## Alternatives

- 移除全部死字段：丢能力，否决。
- 两字段都接线：socket 命名双源冲突，否决。
- bridge 自行读 registry：破坏单职责与路径依赖，否决。

## Boundary

不改 overlay 合并语义、不改 mode id 来源、不改 socket 命名、不放宽门禁。

## Residual risk

未知 mechanism 值静默按"不发 RPC"处理；未来可加 warn logging。
