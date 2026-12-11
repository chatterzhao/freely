# PRD — feedback edit 临时文件与谎报修复

## Goal
discovery stub 路径不再谎报本地写回，临时文件不泄漏；真实本地文档路径与平台更新语义保持不变。

## 实现方案
1. edit 分支引入 `_tmp_issue` 标志，区分 mktemp stub 与真实 issue.md。
2. 只写回真实本地文档；stub 打印 platform-only 提示。
3. stub 在成功/失败路径均清理。
4. 测试以真实源码路径驱动 AT-001 第 4 条与临时文件清理断言，RED→GREEN。

## Dev-Loop Handoff
- owner: I-20261210T100818Z-A
- RED: 基线输出含「local issue.md body updated」且 /tmp 有残留
- GREEN: stub 路径打印 platform-only、/tmp 无残留、真实路径回归通过
