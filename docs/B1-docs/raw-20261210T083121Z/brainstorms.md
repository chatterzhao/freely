# Brainstorms — raw-20261210T083121Z

## 0. 设计意图审计（先于方案）
关键词：freely-package、_write_generated_placeholder、OUTPUT、source tree。命中 `bin/freely-package:216-232,291-295`。三类分层：当前生效=占位写入 $src 再 cp；历史局部=初版误判「生成占位本身错」；权威=`freely-package:196-206` 注释「占位是刻意设计」。矛盾：打包修改自己的输入源码树。二元决策：**继续（实现未完成）**，把占位直接写入 OUTPUT。
### 0.1 全局适配四问
Q1 打包产物完整性；Q2 产物真源是 OUTPUT，源码是只读输入；Q3 无；Q4 不放宽门禁。

## discovery
打包污染被 .gitignore 忽略的源码树 .freely/，并嵌入机器绝对路径。仍相关。

## research
- 证据 1：`:291` `_write_generated_placeholder "$src" ...`。
- 证据 2：`:294-295` 随后 cp "$src" "$dst"。
- 证据 3：本会话多次观察到 develop 上 package 提交包含 .freely 重建。

## decision
判定实现未完成，design_verdict=实现未完成。修法：先算 dst=$OUTPUT/$line，直接 _write_generated_placeholder "$dst"，删除 cp。证据 URL: https://gitee.com/zhaoquan/freely/issues/IL1WLI 。

Decision: 继续实现（已物化 I-20261210T083121Z-A 并完成）。
