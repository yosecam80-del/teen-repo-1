# CTRL-1 | 20261229-140900-BOSZM-LOCAL-PREVIEW-INSTALL-01

- Timestamp: 2026-12-29T14:09:01+07:00.
- Objective: cài APK xem trước tệp LOCAL và mở ứng dụng.
- Approved scope: adb install -r và mở com.boszm/.app.MainActivity.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: 8a3fc088d6a921359c404473d44465d53ed256b5.
- Local baseline: 8a3fc088d6a921359c404473d44465d53ed256b5.
- APK: BoszM/android/app/build/outputs/apk/debug/app-debug.apk.
- Package: com.boszm.
- Backup: NOT_REQUIRED; adb install -r giữ dữ liệu ứng dụng.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-140900-BOSZM-LOCAL-PREVIEW-INSTALL-01.
- Continues: 20261229-LOCAL-TEXT-PREVIEW-01.md.
- Execution status: GENERATED.

## Exact command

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
unset BASH_ENV

GIT_ROOT="$(realpath -e "$HOME/teen-repo-1")"
GIT_ROOT="$(git -C "$GIT_ROOT" rev-parse --show-toplevel)"
GIT_ROOT="$(realpath -e "$GIT_ROOT")"
SOURCE_ROOT="$(realpath -e "$GIT_ROOT/BoszM")"
APK="$(realpath -e "$SOURCE_ROOT/android/app/build/outputs/apk/debug/app-debug.apk")"
ADB="$(realpath -e "$HOME/android-sdk/platform-tools/adb")"

CLOUD_BASELINE="8a3fc088d6a921359c404473d44465d53ed256b5"
LOCAL_BASELINE="$(git -C "$GIT_ROOT" rev-parse HEAD)"
SESSION="$(date +%Y%m%d-%H%M%S)-BOSZM-LOCAL-PREVIEW-INSTALL-01"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION"
PROGRESS="$SOURCE_ROOT/Progress.md"
HISTORY="$SOURCE_ROOT/artifacts/command-history/$SESSION.md"

mkdir -p "$TMP_ROOT" "$(dirname "$HISTORY")"
export PATH="$HOME/android-sdk/platform-tools:$PATH"

printf 'SESSION=%s\n' "$SESSION"
printf 'GIT_ROOT=%s\n' "$GIT_ROOT"
printf 'SOURCE_ROOT=%s\n' "$SOURCE_ROOT"
printf 'APK=%s\n' "$APK"
printf 'ADB=%s\n' "$ADB"
printf 'CLOUD_BASELINE=%s\n' "$CLOUD_BASELINE"
printf 'LOCAL_BASELINE=%s\n' "$LOCAL_BASELINE"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"

# ==================== MUTATE ====================
adb devices -l > "$TMP_ROOT/adb-devices.log" 2>&1

set +e
adb install -r "$APK" > "$TMP_ROOT/install.log" 2>&1
INSTALL_EXIT=$?
set -e

LAUNCH_EXIT=125
if [ "$INSTALL_EXIT" -eq 0 ]; then
    set +e
    adb shell am start -n com.boszm/.app.MainActivity > "$TMP_ROOT/launch.log" 2>&1
    LAUNCH_EXIT=$?
    set -e
fi

adb logcat -d -t 600 > "$TMP_ROOT/logcat.log" 2>&1 || true

INSTALL_RESULT="FAIL"
LAUNCH_RESULT="FAIL"
OVERALL="FAIL"

if [ "$INSTALL_EXIT" -eq 0 ]; then
    INSTALL_RESULT="PASS"
fi

if [ "$LAUNCH_EXIT" -eq 0 ]; then
    LAUNCH_RESULT="PASS"
fi

if [ "$INSTALL_EXIT" -eq 0 ] && [ "$LAUNCH_EXIT" -eq 0 ]; then
    OVERALL="PASS"
fi

cp "$0" "$TMP_ROOT/executed-command.sh"

{
    printf '# CTRL-1 | %s\n\n' "$SESSION"
    printf '%s\n' \
        "- Timestamp: $(date --iso-8601=seconds)." \
        "- Objective: cài APK xem trước tệp LOCAL và mở ứng dụng." \
        "- Approved scope: adb install -r và mở com.boszm/.app.MainActivity." \
        "- Repository: yosecam80-del/teen-repo-1." \
        "- Branch: main." \
        "- Cloud baseline: $CLOUD_BASELINE." \
        "- Local baseline: $LOCAL_BASELINE." \
        "- APK: BoszM/android/app/build/outputs/apk/debug/app-debug.apk." \
        "- Package: com.boszm." \
        "- Backup: NOT_REQUIRED; adb install -r giữ dữ liệu ứng dụng." \
        "- Temporary output: $TMP_ROOT." \
        "- Continues: 20261229-LOCAL-TEXT-PREVIEW-01.md." \
        "- Execution status: GENERATED."
    printf '\n## Exact command\n\n```bash\n'
    cat "$TMP_ROOT/executed-command.sh"
    printf '\n```\n'
    printf '\n## Execution result\n\n'
    printf '%s\n' \
        "- Completed: $(date --iso-8601=seconds)." \
        "- Install result: $INSTALL_RESULT; exit $INSTALL_EXIT." \
        "- Launch result: $LAUNCH_RESULT; exit $LAUNCH_EXIT." \
        "- Runtime UI: NOT VERIFIED; cần Bosz thao tác trực tiếp." \
        "- State: $OVERALL."
} > "$TMP_ROOT/history.new"

python3 - "$TMP_ROOT/history.new" "$HISTORY" <<'PY'
import os
import sys
import tempfile
from pathlib import Path

source = Path(sys.argv[1])
target = Path(sys.argv[2])
fd, temporary = tempfile.mkstemp(prefix="." + target.name + ".", suffix=".new", dir=str(target.parent))
with os.fdopen(fd, "wb") as stream:
    stream.write(source.read_bytes())
    stream.flush()
    os.fsync(stream.fileno())
os.replace(temporary, target)
PY

python3 - "$PROGRESS" "$SESSION" "$INSTALL_RESULT" "$LAUNCH_RESULT" "$OVERALL" "$TMP_ROOT" <<'PY'
import os
import sys
import tempfile
from pathlib import Path
from datetime import datetime

path = Path(sys.argv[1])
session, install_result, launch_result, overall, tmp_root = sys.argv[2:]
progress = path.read_text(encoding="utf-8")

marker = "## Tệp LOCAL — UTF-8 read-only preview — 20261229-LOCAL-TEXT-PREVIEW-01"
start = progress.find(marker)

if start >= 0:
    end = progress.find("\n## ", start + len(marker))
    if end < 0:
        end = len(progress)
    section = progress[start:end]
    section = section.replace("- Build result: PENDING Termux execution.", "- Build result: PASS.")
    section = section.replace("- Install: NOT REQUESTED.", f"- Install: {install_result}.")
    section = section.replace("- State: GENERATED.", f"- State: BUILD PASS; INSTALL {install_result}; RUNTIME UI NOT VERIFIED.")
    progress = progress[:start] + section + progress[end:]

progress += f"""

## LOCAL preview — install and launch — {session}

- Completed: {datetime.now().astimezone().isoformat(timespec="seconds")}.
- Install result: {install_result}.
- Launch result: {launch_result}.
- Overall: {overall}.
- Runtime UI: NOT VERIFIED; cần Bosz thao tác mở tệp và xác nhận.
- Device list: {tmp_root}/adb-devices.log.
- Install log: {tmp_root}/install.log.
- Launch log: {tmp_root}/launch.log.
- Logcat: {tmp_root}/logcat.log.
- Command history: artifacts/command-history/{session}.md.
"""

fd, temporary = tempfile.mkstemp(prefix="." + path.name + ".", suffix=".new", dir=str(path.parent))
with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
    stream.write(progress)
    stream.flush()
    os.fsync(stream.fileno())
os.replace(temporary, path)
PY

# ==================== REPORT ====================
printf '\n========== REPORT ==========\n'
printf 'SESSION=%s\n' "$SESSION"
printf 'CLOUD_BASELINE=%s\n' "$CLOUD_BASELINE"
printf 'LOCAL_BASELINE=%s\n' "$LOCAL_BASELINE"
printf 'INSTALL_RESULT=%s\n' "$INSTALL_RESULT"
printf 'INSTALL_EXIT=%s\n' "$INSTALL_EXIT"
printf 'LAUNCH_RESULT=%s\n' "$LAUNCH_RESULT"
printf 'LAUNCH_EXIT=%s\n' "$LAUNCH_EXIT"
printf 'OVERALL=%s\n' "$OVERALL"
printf 'HISTORY=%s\n' "$HISTORY"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"

printf '\n--- ADB DEVICES ---\n'
cat "$TMP_ROOT/adb-devices.log"

printf '\n--- INSTALL ---\n'
cat "$TMP_ROOT/install.log"

printf '\n--- LAUNCH ---\n'
cat "$TMP_ROOT/launch.log"

printf '\n--- TOUCHED FILES ---\n'
git -C "$GIT_ROOT" status -s

printf '\n--- SHA256 ---\n'
sha256sum "$PROGRESS" "$HISTORY" "$APK"

printf '\n--- GIT DIFF HEAD -- STAT ---\n'
git -C "$GIT_ROOT" diff HEAD --stat

printf '\n--- LOG FILES ---\n'
printf '%s\n' \
    "$TMP_ROOT/adb-devices.log" \
    "$TMP_ROOT/install.log" \
    "$TMP_ROOT/launch.log" \
    "$TMP_ROOT/logcat.log"

if [ "$OVERALL" != "PASS" ]; then
    exit 1
fi
__ww_rc=$?
# Cleanup trace/trap
set +x 2>/dev/null || true
exec 10>&- 2>/dev/null || true
trap - DEBUG 2>/dev/null || true
exit "$__ww_rc"

```

## Execution result

- Completed: 2026-12-29T14:09:01+07:00.
- Install result: PASS; exit 0.
- Launch result: PASS; exit 0.
- Runtime UI: NOT VERIFIED; cần Bosz thao tác trực tiếp.
- State: PASS.
