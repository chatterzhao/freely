# PRD: mktemp 字面 /tmp 模板

把三处生产 mktemp 固定为字面 /tmp 模板，规避 Windows safe-delete 对带盘符路径的拒绝。不改 safe-delete 守卫。
