# Pre-Tests: ACP 工具配置 git-untracked 化（custom-tool-registry.toml）

- issue_id: I-20261205T071215Z-A

## Acceptance Items

### acceptance-1

- id: AT-001
- requirement: tool-registry-query.py 合并项目本地 custom-tool-registry.toml（整块覆盖、custom 为准）；freely init 生成空 custom + .gitignore；tool-registry.toml.example 存在；校验器经合并 registry 识别自定义 tool；基线红
- acceptance_target: 用户可用 git-untracked custom-tool-registry.toml 自助接自定义 ACP，运行与校验都认，且不污染 tracked 文件
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- testing_layer: end-to-end
- target_environment: 临时项目目录（放 custom-tool-registry.toml，含自定义 [demo-acp]）+ tool-registry-query.py 真实调用
- required_evidence: AT-001 GREEN 全 ok；基线（develop）RED（custom 未合并/example 缺失/init 不生成）
- evidence_level: integration
- artifact_ref: docs/system/workspace/scripts/tests/test-custom-tool-registry.py
- test_command: python3 docs/system/workspace/scripts/tests/test-custom-tool-registry.py
- expected_output: SUMMARY: all ok
- expected_RED_output: 基线：custom 合并缺失 / example 缺失 / init 不生成 → 多例 failed
- actual_RED_output: SUMMARY: 0 ok, 4 failed（基线红：无 custom 合并/无 example/无 gitignore）
- actual_output: SUMMARY: 4 ok, 0 failed（GREEN：custom 合并/整块覆盖/example/gitignore 全通过）
- evidence_file: docs/B2-docs/tooling/custom-tool-registry/raw-20261205T071215Z/verification/test-evidence/AT-001-RED.log,AT-001-GREEN.log
- red-green-status: green
- status: passed
- blocker: ''
- task_refs: T1,T2,T3,T4
- case_design: 造一个临时项目根放 custom-tool-registry.toml（定义 [demo-acp]）；断言 tool-registry-query.py --list 含 demo-acp、字段可取；断言 system 同名块被 custom 整块覆盖；断言 freely init 在空目录生成 custom（git-untracked）；静态断言 tool-registry.toml.example 存在且含 claude/codex/opencode/cline。
- red_how: feature RED — develop 上无 custom 合并能力、无 example、init 不生成 → 同一 AT 红。

## Unit

- acceptance_target: custom 合并与整块覆盖语义
- testing_layer: unit
- target_environment: feature/raw-20261205T071215Z-custom-tool-registry
- required_evidence: AT-001 用例
1. python3 docs/system/workspace/scripts/tests/test-custom-tool-registry.py

## Integration

- acceptance_target: 校验器与运行时一致、既有不退化
- testing_layer: integration
- target_environment: test-pre-merge 工位
- required_evidence: bin/test-all --ci 全绿；harness-status 认 custom
1. bin/test-all --ci

## End-to-End

- acceptance_target: 用户在非开发环境自助接自定义 ACP
- testing_layer: end-to-end
- target_environment: 临时项目 + custom-tool-registry.toml
- required_evidence: harness-status 列出自定义 tool；不改 tracked 文件
1. 临时项目内建 custom-tool-registry.toml 后跑 bin/harness-status