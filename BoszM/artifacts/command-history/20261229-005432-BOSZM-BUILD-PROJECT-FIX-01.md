# Command History: 20261229-005432-BOSZM-BUILD-PROJECT-FIX-01

- Session: 20261229-005432-BOSZM-BUILD-PROJECT-FIX-01
- Generated: 2026-12-29T00:54:32+07:00
- Objective: Chạy build runner với đúng Android Gradle project.
- Continues: 20261229-005300-BOSZM-BUILD-RUN-01.
- Root cause: runner mặc định PROJECT_DIR tại Source root thay vì android/.
- Repair: truyền --project "/data/data/com.termux/files/home/teen-repo-1/BoszM/android", không sửa runner.
- Cloud baseline: yosecam80-del/teen-repo-1, branch main, commit e7b98daf7486c9cd35ac99e3b3043e4d2305eae0.
- Local baseline: e7b98daf7486c9cd35ac99e3b3043e4d2305eae0.
- Scope: build-only, không cài APK, cập nhật Progress và command-history.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261229-005432-BOSZM-BUILD-PROJECT-FIX-01.
- Temp: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-005432-BOSZM-BUILD-PROJECT-FIX-01.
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
PROJECT_DIR="$(realpath "$SOURCE_ROOT/android")"
RUNNER="$SOURCE_ROOT/tools/BoszMbuild"
PROGRESS="$SOURCE_ROOT/Progress.md"

SESSION="$(date +%Y%m%d-%H%M%S)-BOSZM-BUILD-PROJECT-FIX-01"
BASELINE="$(git -C "$GIT_ROOT" rev-parse HEAD)"
CLOUD_BASELINE="e7b98daf7486c9cd35ac99e3b3043e4d2305eae0"

HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"
HISTORY="$HISTORY_DIR/$SESSION.md"
BACKUP_ROOT="$HOME/None/backup/BoszM/$SESSION"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION"
RUN_OUTPUT="$TMP_ROOT/build-runner.output"

mkdir -p "$HISTORY_DIR" "$BACKUP_ROOT" "$TMP_ROOT"
cp -p "$PROGRESS" "$BACKUP_ROOT/Progress.md"

# ==================== MUTATE ====================
{
    cat <<META
# Command History: $SESSION

- Session: $SESSION
- Generated: $(date -Iseconds)
- Objective: Chạy build runner với đúng Android Gradle project.
- Continues: 20261229-005300-BOSZM-BUILD-RUN-01.
- Root cause: runner mặc định PROJECT_DIR tại Source root thay vì android/.
- Repair: truyền --project "$PROJECT_DIR", không sửa runner.
- Cloud baseline: yosecam80-del/teen-repo-1, branch main, commit $CLOUD_BASELINE.
- Local baseline: $BASELINE.
- Scope: build-only, không cài APK, cập nhật Progress và command-history.
- Backup: $BACKUP_ROOT.
- Temp: $TMP_ROOT.
- Status: GENERATED.
- Exact executable payload follows.

\`\`\`bash
META
    cat "$0"
    printf '\n%s\n' '```'
} > "$TMP_ROOT/history.new"

mv -f "$TMP_ROOT/history.new" "$HISTORY"

printf '\n========== BUILD EXECUTION ==========\n'
printf 'SESSION=%s\n' "$SESSION"
printf 'PROJECT_DIR=%s\n' "$PROJECT_DIR"
printf 'RUNNER=%s\n' "$RUNNER"
printf 'MODE=BUILD_ONLY_NO_INSTALL\n'

set +e
bash "$RUNNER" --project "$PROJECT_DIR" > "$RUN_OUTPUT" 2>&1
BUILD_EXIT=$?
set -e

cat "$RUN_OUTPUT"

if [ "$BUILD_EXIT" -eq 0 ]; then
    EXECUTION_STATE=PASS
else
    EXECUTION_STATE=FAIL
fi

python3 - "$PROGRESS" "$HISTORY" "$RUN_OUTPUT" "$SESSION" "$BUILD_EXIT" "$EXECUTION_STATE" <<'PY'
import os
import sys
import tempfile
from pathlib import Path
from datetime import datetime

progress_path = Path(sys.argv[1])
history_path = Path(sys.argv[2])
output_path = Path(sys.argv[3])
session, exit_code, state = sys.argv[4:7]

progress = progress_path.read_text(encoding="utf-8")
history = history_path.read_text(encoding="utf-8")
output = output_path.read_text(encoding="utf-8", errors="replace")

def field(name):
    prefix = name + "="
    for line in output.splitlines():
        if line.startswith(prefix):
            return line[len(prefix):].strip()
    return "UNKNOWN"

values = {
    "BUILD_RESULT": field("BUILD_RESULT"),
    "GRADLE_EXIT": field("GRADLE_EXIT"),
    "APK_COUNT": field("APK_COUNT"),
    "AAB_COUNT": field("AAB_COUNT"),
    "INSTALL_RESULT": field("INSTALL_RESULT"),
    "INSTALL_EXIT": field("INSTALL_EXIT"),
}

timestamp = datetime.now().astimezone().isoformat(timespec="seconds")

progress += f"""

## Build project path correction — {session}

- Continues: 20261229-005300-BOSZM-BUILD-RUN-01.
- Root cause: runner mặc định tìm Gradle settings tại Source root.
- Android Gradle project thực tế: android/.
- Repair: gọi runner với --project android/.
- Execution status: {state}.
- Runner exit: {exit_code}.
- BUILD_RESULT: {values["BUILD_RESULT"]}.
- GRADLE_EXIT: {values["GRADLE_EXIT"]}.
- APK_COUNT: {values["APK_COUNT"]}.
- AAB_COUNT: {values["AAB_COUNT"]}.
- INSTALL_RESULT: {values["INSTALL_RESULT"]}.
- INSTALL_EXIT: {values["INSTALL_EXIT"]}.
- Install execution: NOT REQUESTED.
- Output: None/tmp/BoszM/{session}/build-runner.output.
"""

history += f"""

## Execution result

- Completed: {timestamp}.
- Status: {state}.
- Runner exit: {exit_code}.
- Project: android/.
""" + "".join(f"- {key}: {value}.\n" for key, value in values.items())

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

atomic_write(progress_path, progress)
atomic_write(history_path, history)
PY

# ==================== REPORT ====================
printf '\n========== REPORT ==========\n'
printf 'SESSION=%s\n' "$SESSION"
printf 'CLOUD_BASELINE=%s\n' "$CLOUD_BASELINE"
printf 'LOCAL_BASELINE=%s\n' "$BASELINE"
printf 'PROJECT_DIR=%s\n' "$PROJECT_DIR"
printf 'EXECUTION_STATE=%s\n' "$EXECUTION_STATE"
printf 'BUILD_EXIT=%s\n' "$BUILD_EXIT"
printf 'BACKUP_ROOT=%s\n' "$BACKUP_ROOT"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"

printf '\n--- TOUCHED FILES ---\n'
printf '%s\n' "$PROGRESS" "$HISTORY"

printf '\n--- SHA256 ---\n'
sha256sum "$PROGRESS" "$HISTORY" "$RUN_OUTPUT"

printf '\n--- GIT STATUS -s ---\n'
git -C "$GIT_ROOT" status -s

printf '\n--- GIT DIFF HEAD -- STAT ---\n'
git -C "$GIT_ROOT" diff HEAD --stat

exit "$BUILD_EXIT"

__ww_rc=$?
# Cleanup trace/trap
set +x 2>/dev/null || true
exec 10>&- 2>/dev/null || true
trap - DEBUG 2>/dev/null || true
exit "$__ww_rc"

```


## Execution result

- Completed: 2026-12-29T00:54:48+07:00.
- Status: PASS.
- Runner exit: 0.
- Project: android/.
- BUILD_RESULT: PASS.
- GRADLE_EXIT: 0.
- APK_COUNT: 1.
- AAB_COUNT: 0.
- INSTALL_RESULT: NOT_REQUESTED.
- INSTALL_EXIT: 0.
