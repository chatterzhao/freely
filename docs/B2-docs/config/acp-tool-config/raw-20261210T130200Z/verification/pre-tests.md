# Pre-Tests: deploy-skills 读取 ACP skill dir

- issue_id: I-20261210T130200Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 配置声明的 [tool.skill].dir 被识别并用于部署，HOME 展开，回退与 unsupported 保持
- acceptance_target: raw-20261210T130200Z 期望「deploy-skills 应识别 ACP overlay 声明的 skill 目录」
- testing_layer: integration
- target_environment: test-pre-merge-20261210T130200Z-deploy-skills-acp-dir
- required_evidence: 进程级测试输出显示四种情形全部通过，配置解析标记存在
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/acp-tool-config/raw-20261210T130200Z/verification/test-evidence/acceptance-1.log
- test_command: cd <project> && python3 docs/system/workspace/scripts/tests/test-deploy-skills-acp-dir.py > docs/B2-docs/config/acp-tool-config/raw-20261210T130200Z/verification/test-evidence/acceptance-1.log 2>&1
- expected_output: Ran N tests ... OK；配置命中 / HOME 展开 / 硬编码回退 / 未知工具 unsupported 全部 ok
- expected_RED_output: AssertionError: acp skill-dir resolver marker not found in deploy-skills
- actual_RED_output: AssertionError: acp skill-dir resolver marker not found in deploy-skills；Ran 0 tests ... FAILED，证明配置声明未被消费
- actual_output: Ran 4 tests ... OK；配置命中/HOME 展开/硬编码回退/未知工具 unsupported 全部 ok
- evidence_file: docs/B2-docs/config/acp-tool-config/raw-20261210T130200Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: pass
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A1-A6
- case_design: 提取真实 deploy-skills 配置解析块，临时目录写 TOML fixture（命中/hardcoded/unknown），受控 bash 调用断言返回目录
- blocker:
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:
- red_how: fix——改前脚本无配置解析标记，测试无法提取，直接复现「配置声明未被消费」。

### acceptance-2
- id: AT-002
- requirement: 变更通过跨平台门禁
- acceptance_target: docs/CROSS_PLATFORM_CONTRACT.md CP-001~006
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: freely check-cross-platform 退出码 0
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/acp-tool-config/raw-20261210T130200Z/verification/test-evidence/acceptance-2.log
- test_command: cd <project> && freely check-cross-platform --project <project> > docs/B2-docs/config/acp-tool-config/raw-20261210T130200Z/verification/test-evidence/acceptance-2.log 2>&1
- expected_output: 退出码 0，无违规
- expected_RED_output: 引入 bash 反模式则报违规
- actual_RED_output: 静态门禁，RED 阶段无代码变更，不适用
- actual_output: [cross-platform-gate] ok: no known cross-platform anti-pattern found（退出码 0）
- evidence_file: docs/B2-docs/config/acp-tool-config/raw-20261210T130200Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: pass
- blocker:
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:
- red_how: 静态门禁，修复后执行确认未引入反模式。

## Unit
- acceptance_target: 配置解析块的 TOML 读取与 HOME 展开
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: AT-001 四份断言覆盖
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/test-deploy-skills-acp-dir.py` — 验证配置命中/展开/回退/未知（AT-001）。
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:

## Integration
- acceptance_target: deploy-skills 真实部署流程使用配置目录
- testing_layer: integration
- target_environment: test-pre-merge-20261210T130200Z-deploy-skills-acp-dir
- required_evidence: AT-001 证据
- blocker_taxonomy: execution_pending_or_failed
1. `./bin/freely test-lane premerge-integration -- python3 docs/system/workspace/scripts/tests/test-deploy-skills-acp-dir.py` — 在测试工位验证（AT-001）。

## End-to-End
- acceptance_target: 真实 deploy-skills 在 hwdevspace 配置下部署到 ~/.hwcloud/skills
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T130200Z-deploy-skills-acp-dir → develop merge chain
- required_evidence: pr-create-guarded / pr-merge-guarded 门禁回执
- blocker_taxonomy: execution_pending_or_failed
1. `./bin/freely check-cross-platform --project <project>` — 跨平台门禁（AT-002）。
2. `./bin/freely pr-create-guarded ...` → `./bin/freely pr-merge-guarded develop <branch>` — 受控 PR 与合并回执。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 由 dogfood 运行 deploy-skills（配置声明的 hwdevspace skill dir）验证；实际部署目录在测试工位隔离验证，不污染主目录。
