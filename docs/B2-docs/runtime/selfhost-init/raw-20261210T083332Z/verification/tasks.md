# Tasks: I-20261210T083332Z-A

- issue_id: I-20261210T083332Z-A

- [x] S1 ai-auth 目录已存在时跳过初始化（AT-001）
- [x] S2 ensure_repo_hooks_enabled_or_fail 保留宿主 hooksPath，非 git 目录给可执行指引（AT-002）
- [x] S3 hook 资产同步只给 hook 脚本赋可执行位（AT-003）
- [x] S4 --force 下 .gitignore 先备份再追加（AT-004）
- [x] S5 新增契约测试 test-init-nondestructive.py（AT-001~004）
- [x] S6 新增 dogfood-freely 端到端脚本 e2e-dogfood-init.sh（AT-005）
- [x] S7 RED 确认全部失败 → 实现 → GREEN 全绿
- [x] S8 test-pre-merge 工位复验并写证据
