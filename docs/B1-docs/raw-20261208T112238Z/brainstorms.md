# B1 Brainstorms: raw-20261208T112238Z

## 0. 设计意图审计（先于方案）
- 诉求：pr-create 对 absorbed 待关平台 issue 放行，解除死锁。
- 时效：2026-12-08 提出；当天复核时亲自撞上该死锁（080305Z），仍成立。
- 广搜证据：
  - raw issue 原文：「pr-create-guarded Step 0b 要求 raw replica 一致...而 issue-sync promote-finalize 关平台时 raw_closeout_gate 要求『产物已在 develop 或存在指向 develop 的 open PR』。两者互为前置」。
  - 门禁源码：`pr-create-guarded:112` `freely_wt_assert_raw_reconciled_readonly`；`raw_closeout_gate.py:249-254` 关平台需 PR/develop。
  - 既有同类实现：`--dropped-docs-only` lane（raw-20261129T064402Z）——单一 lane helper + gate flag + 只跳过 LOCAL 维度，沿用该模式。
  - 证据结论（二元决策）：死锁真实存在 → continue（实现窄放行），非 dropped/absorbed-to-other。
  - 平台 URL：https://gitee.com/zhaoquan/freely/issues/IL1EI4 ；https://github.com/chatterzhao/freely/issues/5041

## 1. 发散
- A：全局放宽副本对账 → 否决：会掩盖真实漂移。
- B：窄 lane（absorbed + promoted_children + 有平台副本）只跳过 LOCAL 维度，平台事实仍 fail-closed，记 sync-debt → 选 B。

## 2. 收敛决策
- 选 B；四命令完全继承同一 helper；平台关闭仍由 pr-merge 承担。
- 约束：不放宽 dropped/proposed、不放宽平台事实、不删平台副本。

## 3. 终态
- continue → candidate C-20261208T112238Z-A promoted → I-20261208T112238Z-A。
