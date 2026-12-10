#!/usr/bin/env bash
# E2E (raw-20261210T083332Z): run freely init on a real copy of the
# dogfood-freely "event QR check-in" project and assert host assets survive.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P | tr -d '\r')"
ROOT="$(cd "$HERE/../../../../../.." && pwd -P | tr -d '\r')"
FREELY_BIN="$ROOT/bin/freely"
DOGFOOD="${DOGFOOD_PROJECT:-/root/workspace/dogfood-freely}"
INTENT="$ROOT/docs/PROJECT_INTENT.md"
CONSTITUTION="$ROOT/docs/CONSTITUTION.md"

fail() { echo "FAIL: $1" >&2; exit 1; }

TMP="$(mktemp -d /tmp/freely-init-nondestructive.XXXXXX | tr -d '\r')"
trap 'rm -rf "$TMP"' EXIT
cp -R "$DOGFOOD/." "$TMP/"
cd "$TMP"
git init -q 2>/dev/null || true
git -C "$TMP" config user.email test@example.invalid
git -C "$TMP" config user.name test

# A pre-existing config makes init skip its write phase; remove it so the
# guarded write paths under test actually execute.
rm -f .freely/config.toml .freely/config.toml.example

# Plant host-owned assets that init must preserve.
printf '\n# host custom rule\nKEEP_ME=1\n' >> .gitignore
mkdir -p .freely/ai-auth
printf 'host-marker\n' > .freely/ai-auth/marker.txt
git -C "$TMP" config core.hooksPath custom-hooks
mkdir -p .githooks
printf 'host documentation, not a hook\n' > .githooks/README.md
chmod 644 .githooks/README.md
printf '#!/usr/bin/env bash\nexit 0\n' > .githooks/pre-commit
chmod 755 .githooks/pre-commit

timeout 180 "$FREELY_BIN" init --project "$TMP" \
  --intent "$INTENT" --constitution "$CONSTITUTION" \
  --auto --accept-default-autonomy --force --tool-adapter direct \
  --reason "违规绕过门禁中，理由充分，是：验证 --force 分支对宿主 .gitignore 的备份行为，属于 raw-20261210T083332Z 的验收场景" \
  >"$TMP/init.log" 2>&1 || echo "[warn] init returned non-zero; checking host assets anyway"

grep -q 'KEEP_ME=1' .gitignore || fail "host .gitignore rule lost"
grep -q 'host-marker' .freely/ai-auth/marker.txt || fail "host ai-auth marker lost"
[[ "$(git -C "$TMP" config --get core.hooksPath 2>/dev/null | tr -d '\r')" == "custom-hooks" ]] \
  || fail "host core.hooksPath overwritten"
[[ "$(stat -c %a .githooks/README.md 2>/dev/null | tr -d '\r' || stat -f %Lp .githooks/README.md)" == "644" ]] \
  || fail "non-hook file permission changed"
[[ -x .githooks/pre-commit ]] || fail "hook script lost executable bit"
ls .gitignore.freely.bak.* >/dev/null 2>&1 || fail "no .gitignore backup under --force"

echo "ALL HOST ASSETS PRESERVED"
