# Tasks: I-20261210T080526Z-A

- issue_id: I-20261210T080526Z-A

- [x] A1 重构 test-wt-adopt-pr.py fixture，拆出 install_root 与 user_project 两个目录
- [x] A2 新增 test_worktree_lands_in_user_project（RED 用例）
- [x] A3 在 wt-adopt-pr 定义 SELF_ROOT 与 DEV_PROJECT_ROOT 并逐处替换 ROOT_DIR
- [x] A4 运行 RED→GREEN，确保分离场景通过
- [x] A5 运行既有 gate 测试集，确认 doing claim / duplicate / base lane / unpushed divergence 未放宽
- [x] A6 运行自举兼容测试（FREELY_ROOT=项目根，两根本相等）回归通过
- [x] A7 填写 pre-tests RED/GREEN 证据，写 Implementation Decision Note
- [x] A8 freely check-cross-platform + governance-check 通过
