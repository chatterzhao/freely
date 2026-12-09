---
name: freely-ai-cli-availability-manager
description: >-
  Watchdog 控制面中的 availability 子模块。负责 AI CLI 工具的账号可用性检测、
  切号、限流检测与自动恢复探测。

  Use when: AI CLI 工具报认证错误、限流、账号不可用，或需要切换账号。
  触发词："切号"、"限流"、"auth error"、"rate limit"、"认证失败"。
loop: toolchain
owner: runtime
supersedes: [freely-tool-cc-codex-mcp-runtime]
---

# skill:freely-ai-cli-availability-manager

> 这是 `skill:freely-watchdog-control-plane` 的 availability watchdog 子模块。

## 触发条件

1. **启动时**：`freely-auto-loop-orchestrator` 启动 ACP 会话前，按 `AGENT_AI_TOOL`（工具+slot）与 adapter policy 解析当前工具族与 slot
2. **限流时**：监控 AI 输出检测到限流信号，进入 slot-first / cross-tool recovery
3. **凭证失效**：检测到认证失败或 token 过期

## 核心流程

### 1. 启动注入

```
freely-auto-loop-orchestrator 准备启动 ACP 会话
    ↓
调用 skill:freely-ai-cli-availability-manager
    ↓
读取 .freely/agent-table.toml 的 AGENT_AI_TOOL（当前 tool+slot）
    ↓
按 tool-registry.toml 解析 ACP family / alias / adapter policy（默认 acp）
    ↓
返回 tool+slot+adapter 解析结果给 orchestrator
    ↓
orchestrator 经 acp-bridge 启动 ACP 会话
```

### 2. 限流检测与切换（关键流程）

**重要**：availability 真相是 agent-table 的 `AGENT_AI_TOOL` + slot-first recovery + `AI_FALLBACK_TOOLS` cross-tool fallback，不是手工 SIGTERM + 换 env + fork。统一 recovery contract 由 runtime 拥有，不按 rate-limit/auth/network 分叉多套 switch 方法。

```
监控 AI 输出
    ↓
匹配限流模式（见 references/limit-patterns.md）
    ↓
记录当前 tool+slot 与进度到 recovery
    ↓
当前工具 slot family 内寻找下一个可用 slot（slot-first）
    ↓
同工具 slot 全耗尽 → 从 AI_FALLBACK_TOOLS 最左侧重新扫描其他工具（cross-tool）
    ↓
每进入一个 fallback tool，先扫该工具自己的 slot family
    ↓
按会话恢复策略经 ACP fork/resume 恢复
    ↓
全部不可用 → no-launch，earliest-reset 写成显式 tool + slot waiting truth
```

### 3. 会话恢复策略

按优先级尝试：

```
1. 经 ACP `session/fork` 续接当前会话（推荐）
   - claude family（claude-agent-acp）：ACP session/fork
   - codex family（codex-acp）：ACP session/fork
   - 注意：cc / cc-use-codex-cli / kiro-cli / iflow / claude-code 是 claude family 的 registry alias，不提供独立 tool-native 切号/恢复语义
2. 经 ACP `session/resume` 恢复最近会话
3. 启动全新 ACP 会话（session/new）
   - 从 recovery 文件恢复上下文

> 会话 fork/resume 由 ACP adapter 提供；Freely 不把 iflow/kiro 的 tool-native CLI resume 语义当作 canonical。
```

**注意事项**：
- alias 不是独立工具族；切号/恢复以 `AGENT_AI_TOOL` 解析出的 family 与 slot 为准
- adapter 由 `AGENT_AI_TOOL_ADAPTER_POLICY` / `AGENT_AI_TOOL_ADAPTER` 决定，默认 acp；direct 仅遗留兼容
- 工具族与 alias 清单以 tools.md / tool-registry.toml 为准

### 4. 凭证失效处理

```
检测到认证失败（401/403）
    ↓
记录凭证失效事件
    ↓
标记当前 account 为 failed
    ↓
尝试下一个 account
    ↓
如果所有 account 都失效：
    - 暂停循环
    - 通知用户
    - 等待手动干预
```

## 输入

- `tool`: ACP 工具族或 registry alias（从 `AGENT_AI_TOOL` 解析；如 claude/codex/opencode/cline 及 alias）
- `action`: `inject` | `switch` | `status`
- `account`: 可选，指定 account 名称
- `session_id`: 可选，当前会话 ID（用于恢复）

## 输出

- `env_vars`: 需要注入的环境变量字典
- `active_account`: 当前活跃的 account 名称
- `event`: 触发的事件（限流/切换/失效）
- `recovery_hint`: 会话恢复提示（session_id + resume 命令）

## 下一跳

- 正常：返回 `freely-auto-loop-orchestrator` 继续执行
- 限流：调用 `freely-recovery-subagent-governance` 记录事件后继续
- 全部失效：调用 `freely-recovery-subagent-governance` 进入阻塞状态

## References

- [tool-config-matrix.md](references/tool-config-matrix.md) - 各工具的配置模式
- [limit-patterns.md](references/limit-patterns.md) - 限流检测模式
- [account-management.md](references/account-management.md) - Account 配置规范
- [auth-setup.md](references/auth-setup.md) - 授权文件准备与验证
- [process-lifecycle.md](references/process-lifecycle.md) - 进程生命周期与会话恢复
- [cli-interface-design.md](references/cli-interface-design.md) - CLI 接口设计

## 与其他 Skill 的集成

| Skill | 集成方式 |
|-------|----------|
| `freely-constitution-guard` | 预检 account 配置是否完整 |
| `freely-laws-enforcer` | 验证切换事件是否正确记录 |
| `freely-auto-loop-orchestrator` | 提供 AI CLI 启动时的环境变量 |
| `freely-recovery-subagent-governance` | 限流/失效事件触发恢复流程 |
| `freely-watchdog-control-plane` | 作为 umbrella skill 定义 availability / runtime / continuity watchdog 的上层边界 |

## 安全约束

1. **不触碰凭证文件**：Freely 不读取、不复制、不存储凭证
2. **不记录敏感信息**：日志中不包含 token 或 API key
3. **环境变量作用域**：仅注入到 AI CLI 子进程，不污染全局环境
4. **优雅终止**：优先 SIGTERM，超时才 SIGKILL


## 合并自（别名兼容期）

以下章节来自已删并的 skill。原目录已移除，但名字作为 alias 保留在 `skill-map.yaml`，由 `bin/skill-route` 解析到本入口；知识以章节形式承接，不随删并丢失。

### 合并自 freely-tool-cc-codex-mcp-runtime

# skill:freely-tool-cc-codex-mcp-runtime

## 何时使用

- 用户要求安装 `Claude Code`
- 用户要求配置 `CCR` 或其他 provider 让 `Claude Code` 正常工作
- 用户要求在 `Claude Code` 中安装 `Codex MCP`
- 用户要求让 `cc` 模式默认以“在 CC 中调用 Codex”的方式工作
- 用户要求验证 `cc + codex mcp` 是否真的可用

## 目标

- 让 `Claude Code` 主请求先可用
- 在 `Claude Code` 中注册 `codex-cli` MCP
- 为 `tool=cc` 模式提供默认的 Codex capability / runtime policy
- 明确 `mcp__codex-cli__codex` 与 `mcp__codex-cli__codex-reply` 的使用边界

## 工作流

1. 先读 [merged-provider-setup.md](references/merged-provider-setup.md)，确认主 provider 路径。
2. 再读 [merged-mcp-install.md](references/merged-mcp-install.md)，安装或校验 `codex-cli` MCP。
3. 再读 [merged-runtime-policy.md](references/merged-runtime-policy.md)，决定 `auto/step` 模式下的权限映射和 `codex` / `codex-reply` 路由。
4. 最后按 [merged-verification-checklist.md](references/merged-verification-checklist.md) 做端到端验证。

## 不负责

- 不把 Codex 伪装成 `Claude Code` 的底层模型 provider
- 不替代 `tool=codex` 的原生运行路径
- 不负责实现 Freely runtime 本身的代码改动；本 skill 先定义 setup / policy / verification contract

## 关键边界

- `Codex MCP` 不能替代 `Claude Code` 主 provider
- `tool=cc` 的主请求必须先可工作
- `Codex` 在这里是 `cc` 的内部能力，不是 `cc` 的 `model`
- `auto` 模式要同时映射：
  - Claude: `--permission-mode bypassPermissions`
  - Codex MCP: `approval-policy=never`

## References

- [merged-provider-setup.md](references/merged-provider-setup.md)
- [merged-mcp-install.md](references/merged-mcp-install.md)
- [merged-runtime-policy.md](references/merged-runtime-policy.md)
- [merged-verification-checklist.md](references/merged-verification-checklist.md)
