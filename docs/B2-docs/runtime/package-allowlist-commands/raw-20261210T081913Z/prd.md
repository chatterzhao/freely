# PRD: 打包 tools/ 并扩展 parity 门禁

## Goal

安装态必须包含 `docs/system/workspace/tools/` 下被 runtime 字面引用的文件；同类遗漏由门禁在打包前阻断。

## 模块

1. allowlist: 增加 `docs/system/workspace/tools/`（Owner: tooling-maintainer）。
2. parity checker: 新增 tools 子目录 tracked 文件候选集；按字面引用判定 undeclared；JSON 输出新增字段。
3. 测试: AT-001 未声明被检出；AT-002 声明后通过 + 既有 parity 回归。

## 非目标

- 不自动包含整个 workspace；不改其它打包清单。
