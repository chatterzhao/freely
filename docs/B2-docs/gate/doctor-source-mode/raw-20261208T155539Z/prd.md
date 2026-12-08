# PRD: doctor 源码模式豁免

`install_state.check_state` 检测 bin/freely 非 symlink 且在项目内时返回 ok/mode=source；安装模式仍严格 fail-closed。
