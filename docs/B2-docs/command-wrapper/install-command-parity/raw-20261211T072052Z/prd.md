# PRD: package-runtime-file-parity 注释误报修复

- issue_id: I-20261211T072052Z-A

## 目标

runtime-file-parity 只将真实运行时代码中的路径引用视为依赖；注释里的 doc-only 文件不再导致 packaging abort。

## 需求

1. `_runtime_text` 过滤 `#` 整行注释。
2. 行为测试证明 RED→GREEN，且真实未声明引用仍被检出。
3. 既有 packaging parity 测试保持全绿。

## 边界

不改 allowlist，不删除既有注释，不削弱门禁。
