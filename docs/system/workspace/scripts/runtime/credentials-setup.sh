#!/usr/bin/env bash
# freely credentials-setup — 平台访问凭据（Access Token）交互式引导与一键配置
#
# 实现依据 gitee issue IL0H31（§1 引导文件 + §2 交互脚本，bash 版）。
#
# 为什么需要 Token：
#   SSH 密钥只能做 git 的 clone/pull/push；issue/PR/label 等操作走平台 REST API，
#   必须用 API Token。两者用途不同。
#
# 功能：
#   - 选择平台（github / gitee / 两者）
#   - 打开对应「建 token」页面，提示所需 Read and write 权限
#   - 隐藏输入粘贴 token
#   - 写入正确的 OS 路径/字段（换行安全：先删同名键再追加、补尾换行）
#   - 设置文件权限（Linux/macOS chmod 600；Windows/Git Bash icacls 限本人）
#   - 多平台依次配置
#   token 只写本地文件，脚本不回显、不打印 token 值。
#
# 用法：
#   freely credentials-setup                # 交互式引导
#   freely credentials-setup --check        # 只查看解析到的文件路径与已配置键（不打印值）
#   freely credentials-setup --file <path>  # 指定写入文件（覆盖自动解析）
#   freely credentials-setup -h | --help
#
# 目标文件解析顺序（与 docs/system/workspace/scripts/runtime/freely_user_env.py 对齐）：
#   1) 环境变量 FREELY_ENV_FILE
#   2) 引导文件 <FREELY_HOME>/.env 里的 FREELY_ENV_FILE 指针
#   3) 已存在的默认候选：$XDG_CONFIG_HOME/freely/credentials.env 或 ~/.freely/credentials.env
#      （Windows/Git Bash：%APPDATA%\Freely\credentials.env 或 ~\.freely\credentials.env）
#   4) 都不存在 → 用首选路径 $XDG_CONFIG_HOME/freely/credentials.env
set -euo pipefail

# ---------- 颜色（非 tty 自动关闭）----------
if [ -t 1 ]; then
  C_RESET=$'\033[0m'; C_B=$'\033[1m'; C_DIM=$'\033[2m'; C_RED=$'\033[31m'
  C_GRN=$'\033[32m'; C_YLW=$'\033[33m'; C_CYN=$'\033[36m'
else
  C_RESET=''; C_B=''; C_DIM=''; C_RED=''; C_GRN=''; C_YLW=''; C_CYN=''
fi
info()  { printf '%s\n' "$*"; }
bold()  { printf '%s%s%s\n' "$C_B" "$*" "$C_RESET"; }
warn()  { printf '%s%s%s\n' "$C_YLW" "$*" "$C_RESET" >&2; }
err()   { printf '%s%s%s\n' "$C_RED" "$*" "$C_RESET" >&2; }

OVERRIDE_FILE=""
ENV_FILE=""
SELECTED=()

# ---------- 路径解析（对齐 freely_user_env.py）----------
user_home() { printf '%s' "${HOME:-$(eval echo ~)}"; }

is_windows_shell() {
  case "$(uname -s 2>/dev/null || echo)" in
    MINGW*|MSYS*|CYGWIN*) return 0 ;;
  esac
  [ -n "${APPDATA:-}" ] && [ "${OS:-}" = "Windows_NT" ]
}

freely_home() {
  if [ -n "${FREELY_HOME:-}" ]; then printf '%s' "$FREELY_HOME"; else printf '%s' "$(user_home)/.freely"; fi
}
bootstrap_env_file() { printf '%s' "$(freely_home)/.env"; }

# 读取文件中某键的值（忽略注释行；后出现的覆盖前面的；去首尾引号）。不回显。
value_in_file() {
  local f="$1" k="$2"
  [ -f "$f" ] || return 0
  awk -v k="$k" '
    /^[[:space:]]*#/ { next }
    {
      line=$0
      sub(/^[[:space:]]+/,"",line)
      if (index(line, k "=") == 1) {
        v = substr(line, length(k)+2)
        if (v ~ /^".*"$/ || v ~ /^\047.*\047$/) v = substr(v,2,length(v)-2)
        val = v
      }
    }
    END { if (val != "") printf "%s", val }
  ' "$f"
}

default_candidates() {
  if is_windows_shell; then
    [ -n "${APPDATA:-}" ] && printf '%s\n' "$APPDATA/Freely/credentials.env"
    printf '%s\n' "$(user_home)/.freely/credentials.env"
  else
    printf '%s\n' "${XDG_CONFIG_HOME:-$(user_home)/.config}/freely/credentials.env"
    printf '%s\n' "$(user_home)/.freely/credentials.env"
  fi
}

resolve_env_file() {
  if [ -n "${FREELY_ENV_FILE:-}" ]; then printf '%s' "$FREELY_ENV_FILE"; return; fi
  local bs pointed f
  bs="$(bootstrap_env_file)"
  pointed="$(value_in_file "$bs" FREELY_ENV_FILE)"
  if [ -n "$pointed" ]; then printf '%s' "$pointed"; return; fi
  while IFS= read -r f; do
    [ -n "$f" ] && [ -f "$f" ] && { printf '%s' "$f"; return; }
  done < <(default_candidates)
  default_candidates | head -n1
}

# ---------- 换行安全的写键（去重同名键 + 补尾换行 + 600 权限）----------
upsert_key() {
  local file="$1" key="$2" val="$3"
  local dir; dir="$(dirname "$file")"
  mkdir -p "$dir"
  local tmp; tmp="$(mktemp "${dir}/.credentials.env.XXXXXX")"
  if [ -f "$file" ]; then
    awk -v k="$key" '
      { line=$0; sub(/^[[:space:]]+/,"",line); if (index(line, k "=") == 1) next; print }
    ' "$file" > "$tmp"
  fi
  if [ -s "$tmp" ] && [ -n "$(tail -c 1 "$tmp" 2>/dev/null || true)" ]; then printf '\n' >> "$tmp"; fi
  printf '%s=%s\n' "$key" "$val" >> "$tmp"
  chmod 600 "$tmp" 2>/dev/null || true
  mv -f "$tmp" "$file"
  chmod 600 "$file" 2>/dev/null || true
  if is_windows_shell && command -v icacls >/dev/null 2>&1; then
    local wfile; wfile="$(command -v cygpath >/dev/null 2>&1 && cygpath -w "$file" || printf '%s' "$file")"
    icacls "$wfile" /inheritance:r /grant:r "${USERNAME:-$USER}:F" >/dev/null 2>&1 || true
  fi
  return 0
}

# ---------- 隐藏输入 ----------
read_secret() {
  local prompt="$1" val=""
  if [ -t 0 ]; then
    printf '%s' "$prompt" >&2
    IFS= read -rs val || true
    printf '\n' >&2
  else
    IFS= read -r val || true
  fi
  printf '%s' "$val"
}

# ---------- 尽力打开浏览器 ----------
open_url() {
  local url="$1"
  if command -v xdg-open    >/dev/null 2>&1; then xdg-open "$url"    >/dev/null 2>&1 && return 0 || true; fi
  if command -v open        >/dev/null 2>&1; then open "$url"        >/dev/null 2>&1 && return 0 || true; fi
  if command -v cmd.exe     >/dev/null 2>&1; then cmd.exe /c start "" "$url" >/dev/null 2>&1 && return 0 || true; fi
  if command -v powershell.exe >/dev/null 2>&1; then powershell.exe -NoProfile -Command "Start-Process '$url'" >/dev/null 2>&1 && return 0 || true; fi
  return 1
}

# ---------- 选平台 ----------
select_platforms() {
  SELECTED=()
  info ""
  bold "选择要配置的平台（空格/逗号分隔编号，直接回车 = 两者都配）"
  info "  1) github"
  info "  2) gitee"
  local ans=""
  if [ -t 0 ]; then
    printf '请输入编号（如 1 / 2 / 1 2）: ' >&2
    IFS= read -r ans || true
  else
    IFS= read -r ans || true
  fi
  [ -z "$ans" ] && ans="all"
  case "$ans" in
    *all*|*both*|*ALL*|*Both*|*都*|*两者*) SELECTED=(github gitee) ;;
    *)
      case "$ans" in *1*|*github*|*GitHub*) SELECTED+=(github);; esac
      case "$ans" in *2*|*gitee*|*Gitee*)   SELECTED+=(gitee);;  esac
      ;;
  esac
  if [ "${#SELECTED[@]}" -eq 0 ]; then err "未识别平台选择：$ans"; exit 2; fi
}

# ---------- 单平台引导 ----------
setup_platform() {
  local plat="$1" name="" field="" url="" perms="" classic=""
  case "$plat" in
    github)
      name="GitHub"; field="GITHUB_ACCESS_TOKEN"
      url="https://github.com/settings/personal-access-tokens/new"
      classic="https://github.com/settings/tokens"
      perms="Contents / Issues / Pull requests / Metadata = Read and write（若用于 CI，再加 Workflows = Read and write）"
      ;;
    gitee)
      name="Gitee"; field="GITEE_ACCESS_TOKEN"
      url="https://gitee.com/profile/personal_access_tokens"
      perms="projects / issues / pull_requests = 读写（Read and write）"
      ;;
  esac
  info ""
  bold "── 配置 ${name} ──"
  info "1) 建 token 页面：${C_CYN}${url}${C_RESET}"
  if [ -n "$classic" ]; then info "   ${C_DIM}（Classic 备选：${classic}，勾选 repo）${C_RESET}"; fi
  info "2) 需要的权限：${perms}"
  info "3) 创建后复制 token，回到这里粘贴（输入不回显）。"
  if open_url "$url"; then
    info "   ${C_DIM}（已尝试打开浏览器；若没弹出请手动打开上面的链接）${C_RESET}"
  else
    info "   ${C_DIM}（请手动打开上面的链接）${C_RESET}"
  fi
  local tok=""
  tok="$(read_secret "粘贴 ${name} token（留空跳过）: ")"
  tok="${tok//[[:space:]]/}"
  if [ -z "$tok" ]; then warn "  已跳过 ${name}（未输入）"; return 0; fi
  upsert_key "$ENV_FILE" "$field" "$tok"
  info "   ${C_GRN}✓ 已写入${C_RESET} ${field} → ${ENV_FILE}"
}

# ---------- 交互主流程 ----------
interactive_main() {
  ENV_FILE="${OVERRIDE_FILE:-$(resolve_env_file)}"
  info ""
  bold "freely 平台凭据（Access Token）引导配置"
  info "${C_DIM}token 用于 issue/PR 等 API 操作；SSH 只能 git push/pull，二者不同。${C_RESET}"
  info "目标文件：${C_CYN}${ENV_FILE}${C_RESET}"
  select_platforms
  local p
  for p in "${SELECTED[@]}"; do setup_platform "$p"; done
  info ""
  bold "完成。"
  info "凭据文件：${ENV_FILE}（权限已设为 600）"
  info "可随时校验：${C_CYN}freely credentials-setup --check${C_RESET}"
  info "${C_DIM}提示：正在运行的 freely 进程可能需要重启才能读到新凭据。${C_RESET}"
}

# ---------- 检查模式 ----------
check_main() {
  ENV_FILE="${OVERRIDE_FILE:-$(resolve_env_file)}"
  bold "freely 凭据检查"
  info "平台配置(FREELY_REPO_PLATFORMS)：${FREELY_REPO_PLATFORMS:-（未设置）}"
  if [ -f "$ENV_FILE" ]; then
    info "凭证文件：${ENV_FILE} ${C_GRN}（存在）${C_RESET}"
  else
    info "凭证文件：${ENV_FILE} ${C_YLW}（不存在，尚未配置）${C_RESET}"
  fi
  local k v found=0
  for k in GITHUB_ACCESS_TOKEN GH_TOKEN GITHUB_TOKEN GITEE_ACCESS_TOKEN GITEE_TOKEN; do
    if [ -n "${!k:-}" ]; then info "  ${C_GRN}${k}: 已设置${C_RESET}（环境变量）"; found=1; continue; fi
    v="$(value_in_file "$ENV_FILE" "$k")"
    if [ -n "$v" ]; then info "  ${C_GRN}${k}: 已设置${C_RESET}（文件）"; found=1
    else info "  ${C_DIM}${k}: 未设置${C_RESET}"; fi
  done
  if [ -f "$ENV_FILE" ]; then
    local mode; mode="$(stat -c '%a' "$ENV_FILE" 2>/dev/null || stat -f '%Lp' "$ENV_FILE" 2>/dev/null || echo '?')"
    info "文件权限：${mode}（建议 600）"
  fi
  if [ "$found" -eq 0 ]; then warn "尚未配置任何平台 token。运行：freely credentials-setup"; fi
}

usage() {
  cat <<'EOF'
freely credentials-setup — 平台访问凭据(Access Token)引导与一键配置

用法：
  freely credentials-setup                交互式引导（选平台→建 token→粘贴→自动写入）
  freely credentials-setup --check        查看解析到的凭证文件与已配置键（不打印 token 值）
  freely credentials-setup --file <path>  指定写入文件
  freely credentials-setup -h | --help

说明：
  - GitHub 建 token：https://github.com/settings/personal-access-tokens/new
      （Contents/Issues/Pull requests/Metadata = Read and write）
  - Gitee 建 token：https://gitee.com/profile/personal_access_tokens
      （projects/issues/pull_requests = 读写）
  - 默认写入（与 freely_user_env.py 一致）：$XDG_CONFIG_HOME/freely/credentials.env
    或 ~/.freely/credentials.env；Windows：%APPDATA%\Freely\credentials.env
  - 字段：GitHub=GITHUB_ACCESS_TOKEN，Gitee=GITEE_ACCESS_TOKEN
EOF
}

# ---------- 入口 ----------
while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --check)   check_main; exit 0 ;;
    --file)    OVERRIDE_FILE="${2:-}"; [ -n "$OVERRIDE_FILE" ] || { err "--file 需要路径"; exit 2; }; shift 2 ;;
    --file=*)  OVERRIDE_FILE="${1#*=}"; shift ;;
    *)         err "未知参数：$1"; usage; exit 2 ;;
  esac
done
interactive_main
