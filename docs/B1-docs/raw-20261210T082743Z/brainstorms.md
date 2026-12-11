# Brainstorms — raw-20261210T082743Z

> 结论：**继续**，单一 candidate `C-20261210T082743Z-A`

## 0. 设计意图审计（先于方案）
- 关键词广搜：`requirements.txt` 命中 scripts/commands/check_python_deps.py:10；`package-allowlist` 命中 docs/system/workspace/package-allowlist.txt、bin/freely-package:25；`uvicorn` 命中 scripts/runtime/a2a/a2a_server.py:40 与 raw-20261208T152209Z。
- 三类分层：当前生效实现 = package-allowlist.txt（无 requirements.txt）；权威复核 = raw-20261208T152209Z 干净环境实测（a2a-sdk[http-server] 含 uvicorn）；历史论断 = 本 issue 初版「uvicorn 未声明」（与实测冲突，撤回）。
- 矛盾清单：初版「uvicorn 未声明」vs 干净实测「extra 传递依赖含 uvicorn」→ 撤回该论断；打包缺口 grep 零命中 vs check_python_deps 依赖该文件 → 缺口成立。
- 二元决策：**继续**。平台 gitee IL1WJY https://gitee.com/zhaoquan/freely/issues/IL1WJY 、github #5268 https://github.com/chatterzhao/freely/issues/5268 为同一 claim，无覆盖者。
- Q1 副本传播/打包能力；Q2 与既有 allowlist 共享职责，单一真源；Q3 无反设计；Q4 门禁测路径一致性，用单测钉住清单条目。

## 0.1 全局适配四问
- Q1：打包清单能力缺口。Q2：package-allowlist.txt 为唯一真源。Q3：无结构性冲突。Q4：以单元断言覆盖清单条目。
