# Tasks: I-20261130T073134Z-A

- [x] A1: 统一 Bash/Python 路径契约，修复 init mkdir、candidate 初始化与 TOML list 序列化。
- [x] A2: 增加 PyYAML/symlink 预检与 Developer Mode fail-fast，sync-tooling 失败显式告警。
- [x] A3: package 使用 Path.resolve containment，生成 Git Bash 与原生 Windows launcher（containment 已 GREEN；合法 activate 待 raw-20261130T095609Z）。
- [x] A4: 实现 test-windows-bootstrap.py 与 Windows fresh-clone E2E，收集 RED/GREEN 真机证据。
- [x] A5: 更新 README/安装文档，运行 macOS/Linux 回归与 UTF-8 raw 合并后的 restack 复测（README 与 Windows 回归已完成；macOS/Linux 与 restack 待依赖合并）。
- [x] A6: 在 test-pre-merge 完成全绿（restack 后 HEAD 372e34c8f，test-gate TEST_STATUS=completed，test-windows-bootstrap.py 5/5 OK），执行 pr-create/review/merge/wt-close。
