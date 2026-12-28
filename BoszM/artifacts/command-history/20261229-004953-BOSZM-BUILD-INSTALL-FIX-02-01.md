# Command History: 20261229-004953-BOSZM-BUILD-INSTALL-FIX-02-01

- Session: 20261229-004953-BOSZM-BUILD-INSTALL-FIX-02-01
- Generated: 2026-12-29T00:49:53+07:00
- Objective: Sửa vị trí khởi tạo và báo cáo INSTALL_RESULT trong BoszMbuild.
- Cloud baseline: yosecam80-del/teen-repo-1, branch main, commit bfa083d12d4ca97f0bc66323fab77bc39511d7e7.
- Local baseline: bfa083d12d4ca97f0bc66323fab77bc39511d7e7.
- Approved scope: BoszM/tools/BoszMbuild và BoszM/Progress.md.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261229-004953-BOSZM-BUILD-INSTALL-FIX-02-01.
- Temp: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-004953-BOSZM-BUILD-INSTALL-FIX-02-01.
- Status: GENERATED.
- Exact executable payload follows.

```bash
shopt -s expand_aliases
unset BASH_ENV
if [ -n "${WW_LIVE_ENV:-}" ] && [ -r "$WW_LIVE_ENV" ]; then
	source "$WW_LIVE_ENV"
else
	if [ -f "/data/data/com.termux/files/home/WWW/config/dump/aliases" ]; then source "/data/data/com.termux/files/home/WWW/config/dump/aliases"; elif [ -f "$HOME/.bash_aliases" ]; then source "$HOME/.bash_aliases"; fi
	if [ -f "/data/data/com.termux/files/home/WWW/config/dump/functions" ]; then source "/data/data/com.termux/files/home/WWW/config/dump/functions"; elif [ -f "$HOME/.bash_functions" ]; then source "$HOME/.bash_functions"; fi
fi
ẃ() { WW_ROOT="/data/data/com.termux/files/home/WWW" command "/data/data/com.termux/files/home/WWW/bin/ww-bin" "$@"; }
termux-clipboard-get() {
	if [ -n "${WW_FAKE_CLIP:-}" ] && [ -f "$WW_FAKE_CLIP" ]; then
		cat "$WW_FAKE_CLIP"
	else
		command termux-clipboard-get "$@"
	fi
}
termux-clipboard-set() {
	if [ -n "${WW_FAKE_CLIP:-}" ]; then
		cat > "$WW_FAKE_CLIP"
	else
		command termux-clipboard-set "$@"
	fi
}
# Xtrace (default OFF, WW_XTRACE=1 on)
if [ "${WW_XTRACE:-0}" = "1" ]; then
  exec 10>"$WW_XTRACE_LOG" 2>/dev/null
  export BASH_XTRACEFD=10
  export PS4='__WWXT__ L${LINENO}: '
  set -x
fi
# DEBUG trap (default ON, WW_DEBUG_TRAP=0 off)
if [ "${WW_DEBUG_TRAP:-1}" != "0" ]; then
  __ww_trap() { if [ -n "${__WW_IN_TRAP:-}" ]; then return; fi; __WW_IN_TRAP=1; printf '%s\n' "$BASH_COMMAND" >> "$WW_TRAP_LOG"; unset __WW_IN_TRAP; }
  trap '__ww_trap' DEBUG
fi
# __WW_CONTENT_START__
#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

# ==================== SETUP ====================
GIT_ROOT="$(realpath "$(git -C "$HOME/teen-repo-1" rev-parse --show-toplevel)")"
SOURCE_ROOT="$(realpath "$GIT_ROOT/BoszM")"
RUNNER="$SOURCE_ROOT/tools/BoszMbuild"
PROGRESS="$SOURCE_ROOT/Progress.md"

SESSION="$(date +%Y%m%d-%H%M%S)-BOSZM-BUILD-INSTALL-FIX-02-01"
BASELINE="$(git -C "$GIT_ROOT" rev-parse HEAD)"
CLOUD_BASELINE="bfa083d12d4ca97f0bc66323fab77bc39511d7e7"

HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"
HISTORY="$HISTORY_DIR/$SESSION.md"
BACKUP_ROOT="$HOME/None/backup/BoszM/$SESSION"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION"

mkdir -p "$HISTORY_DIR" "$BACKUP_ROOT" "$TMP_ROOT"

cp -p "$RUNNER" "$BACKUP_ROOT/BoszMbuild"
cp -p "$PROGRESS" "$BACKUP_ROOT/Progress.md"

# ==================== MUTATE ====================
{
    cat <<META
# Command History: $SESSION

- Session: $SESSION
- Generated: $(date -Iseconds)
- Objective: Sửa vị trí khởi tạo và báo cáo INSTALL_RESULT trong BoszMbuild.
- Cloud baseline: yosecam80-del/teen-repo-1, branch main, commit $CLOUD_BASELINE.
- Local baseline: $BASELINE.
- Approved scope: BoszM/tools/BoszMbuild và BoszM/Progress.md.
- Backup: $BACKUP_ROOT.
- Temp: $TMP_ROOT.
- Status: GENERATED.
- Exact executable payload follows.

\`\`\`bash
META
    cat "$0"
    printf '\n%s\n' '```'
} > "$HISTORY"

python3 - "$RUNNER" "$PROGRESS" "$SESSION" <<'PY'
import sys
import tempfile
import os
from pathlib import Path

runner_path = Path(sys.argv[1])
progress_path = Path(sys.argv[2])
session = sys.argv[3]

source = runner_path.read_text(encoding="utf-8")
progress = progress_path.read_text(encoding="utf-8")

early_block = (
    "printf 'BUILD_LOG=%s\\\\n' \"$BUILD_LOG\"\n"
    "printf 'INSTALL_REQUEST=%s\\\\n' \"$INSTALL_REQUEST\"\n"
    "printf 'INSTALL_RESULT=%s\\\\n' \"$INSTALL_RESULT\"\n"
    "printf 'INSTALL_EXIT=%s\\\\n' \"$INSTALL_EXIT\""
)

if source.count(early_block) != 1:
    raise SystemExit("PATCH_STOP: early install reporting block marker mismatch")

source = source.replace(
    early_block,
    "printf 'BUILD_LOG=%s\\\\n' \"$BUILD_LOG\"",
    1
)

summary_block = (
    "printf 'AAB_COUNT=%s\\\\n' \"$AAB_COUNT\"\n"
    "printf 'BUILD_LOG=%s\\\\n' \"$BUILD_LOG\""
)

if source.count(summary_block) != 1:
    raise SystemExit("PATCH_STOP: final build summary marker mismatch")

source = source.replace(
    summary_block,
    summary_block + "\n"
    "printf 'INSTALL_REQUEST=%s\\\\n' \"$INSTALL_REQUEST\"\n"
    "printf 'INSTALL_RESULT=%s\\\\n' \"$INSTALL_RESULT\"\n"
    "printf 'INSTALL_EXIT=%s\\\\n' \"$INSTALL_EXIT\"",
    1
)

progress_section = f"""

## Build runner reporting-order repair

- Session: {session}.
- Source review found install result fields were printed before initialization.
- Cause: reporting block was inserted at the first BUILD_LOG marker instead of final BUILD SUMMARY.
- Repair: move install reporting fields into final BUILD SUMMARY.
- Install execution conditions and ADB policy remain unchanged.
- Runtime build/install result: pending Termux execution.
"""

progress += progress_section

def atomic_write(path, content):
    fd, temp_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".new",
        dir=str(path.parent)
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_name, path)
    except BaseException:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise

atomic_write(runner_path, source)
atomic_write(progress_path, progress)
PY

# ==================== REPORT ====================
printf '\n========== REPORT ==========\n'
printf 'SESSION=%s\n' "$SESSION"
printf 'CLOUD_BASELINE=%s\n' "$CLOUD_BASELINE"
printf 'LOCAL_BASELINE=%s\n' "$BASELINE"
printf 'BACKUP_ROOT=%s\n' "$BACKUP_ROOT"
printf 'HISTORY=%s\n' "$HISTORY"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"

printf '\n--- TOUCHED FILES ---\n'
printf '%s\n' "$RUNNER" "$PROGRESS" "$HISTORY"

printf '\n--- SHA256 ---\n'
sha256sum "$RUNNER" "$PROGRESS" "$HISTORY"

printf '\n--- GIT STATUS -s ---\n'
git -C "$GIT_ROOT" status -s

printf '\n--- GIT DIFF HEAD -- STAT ---\n'
git -C "$GIT_ROOT" diff HEAD --stat
__ww_rc=$?
# Cleanup trace/trap
set +x 2>/dev/null || true
exec 10>&- 2>/dev/null || true
trap - DEBUG 2>/dev/null || true
exit "$__ww_rc"

```
