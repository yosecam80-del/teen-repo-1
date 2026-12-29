# CTRL-1 | 20261229-075756-BOSZM-LOCAL-FILES-INSTALL-01

- Timestamp: 2026-12-29T07:57:56+07:00.
- Objective: cài APK Tệp LOCAL đã build PASS và mở ứng dụng.
- Approved scope: cài/update BoszM bằng runner --install; mở app sau khi cài thành công.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: afed67db534539ffb3fec45b72d0fc40eec23ce8.
- Local baseline: afed67db534539ffb3fec45b72d0fc40eec23ce8.
- Source root: BoszM/.
- Project: android/.
- Runner: tools/BoszMbuild.
- Expected APK: android/app/build/outputs/apk/debug/app-debug.apk.
- Package: com.boszm.
- Backup: NOT_REQUIRED; adb install -r giữ dữ liệu ứng dụng hiện có.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-075756-BOSZM-LOCAL-FILES-INSTALL-01.
- Execution status: GENERATED.

## Exact command

```bash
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
# ==================== SETUP ====================
GIT_ROOT="$(git -C "$HOME/teen-repo-1" rev-parse --show-toplevel)"
GIT_ROOT="$(git -C "$HOME/teen-repo-1" rev-parse --show-toplevel)"
GIT_ROOT="$(realpath -e "$GIT_ROOT")"
GIT_ROOT="$(realpath -e "$GIT_ROOT")"
SOURCE_ROOT="$(realpath -e "$GIT_ROOT/BoszM")"
SOURCE_ROOT="$(realpath -e "$GIT_ROOT/BoszM")"
PROJECT_DIR="$(realpath -e "$SOURCE_ROOT/android")"
PROJECT_DIR="$(realpath -e "$SOURCE_ROOT/android")"
RUNNER="$(realpath -e "$SOURCE_ROOT/tools/BoszMbuild")"
RUNNER="$(realpath -e "$SOURCE_ROOT/tools/BoszMbuild")"


CLOUD_BASELINE="afed67db534539ffb3fec45b72d0fc40eec23ce8"
CLOUD_BASELINE="afed67db534539ffb3fec45b72d0fc40eec23ce8"
LOCAL_BASELINE="$(git -C "$GIT_ROOT" rev-parse HEAD)"
LOCAL_BASELINE="$(git -C "$GIT_ROOT" rev-parse HEAD)"
SESSION="$(date +%Y%m%d-%H%M%S)-BOSZM-LOCAL-FILES-INSTALL-01"
SESSION="$(date +%Y%m%d-%H%M%S)-BOSZM-LOCAL-FILES-INSTALL-01"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION"
PROGRESS="$SOURCE_ROOT/Progress.md"
PROGRESS="$SOURCE_ROOT/Progress.md"
HISTORY="$SOURCE_ROOT/artifacts/command-history/$SESSION.md"
HISTORY="$SOURCE_ROOT/artifacts/command-history/$SESSION.md"
APK="$PROJECT_DIR/app/build/outputs/apk/debug/app-debug.apk"
APK="$PROJECT_DIR/app/build/outputs/apk/debug/app-debug.apk"


mkdir -p "$TMP_ROOT" "$(dirname "$HISTORY")"
mkdir -p "$TMP_ROOT" "$(dirname "$HISTORY")"
export PATH="$HOME/android-sdk/platform-tools:$PATH"
export PATH="$HOME/android-sdk/platform-tools:$PATH"


printf '%s\n' \
printf '%s\n' \
    "SESSION=$SESSION" \
    "SESSION=$SESSION" \
    "GIT_ROOT=$GIT_ROOT" \
    "GIT_ROOT=$GIT_ROOT" \
    "SOURCE_ROOT=$SOURCE_ROOT" \
    "SOURCE_ROOT=$SOURCE_ROOT" \
    "PROJECT_DIR=$PROJECT_DIR" \
    "PROJECT_DIR=$PROJECT_DIR" \
    "CLOUD_BASELINE=$CLOUD_BASELINE" \
    "CLOUD_BASELINE=$CLOUD_BASELINE" \
    "LOCAL_BASELINE=$LOCAL_BASELINE" \
    "LOCAL_BASELINE=$LOCAL_BASELINE" \
    "TMP_ROOT=$TMP_ROOT"
    "TMP_ROOT=$TMP_ROOT"


cp "$0" "$TMP_ROOT/executed-command.sh"
cp "$0" "$TMP_ROOT/executed-command.sh"


{
{
    printf '# CTRL-1 | %s\n\n' "$SESSION"
    printf '# CTRL-1 | %s\n\n' "$SESSION"
    printf '%s\n' \
    printf '%s\n' \
        "- Timestamp: $(date --iso-8601=seconds)." \
        "- Timestamp: $(date --iso-8601=seconds)." \
        "- Objective: cài APK Tệp LOCAL đã build PASS và mở ứng dụng." \
        "- Objective: cài APK Tệp LOCAL đã build PASS và mở ứng dụng." \
        "- Approved scope: cài/update BoszM bằng runner --install; mở app sau khi cài thành công." \
        "- Approved scope: cài/update BoszM bằng runner --install; mở app sau khi cài thành công." \
        "- Repository: yosecam80-del/teen-repo-1." \
        "- Repository: yosecam80-del/teen-repo-1." \
        "- Branch: main." \
        "- Branch: main." \
        "- Cloud baseline: $CLOUD_BASELINE." \
        "- Cloud baseline: $CLOUD_BASELINE." \
        "- Local baseline: $LOCAL_BASELINE." \
        "- Local baseline: $LOCAL_BASELINE." \
        "- Source root: BoszM/." \
        "- Source root: BoszM/." \
        "- Project: android/." \
        "- Project: android/." \
        "- Runner: tools/BoszMbuild." \
        "- Runner: tools/BoszMbuild." \
        "- Expected APK: android/app/build/outputs/apk/debug/app-debug.apk." \
        "- Expected APK: android/app/build/outputs/apk/debug/app-debug.apk." \
        "- Package: com.boszm." \
        "- Package: com.boszm." \
        "- Backup: NOT_REQUIRED; adb install -r giữ dữ liệu ứng dụng hiện có." \
        "- Backup: NOT_REQUIRED; adb install -r giữ dữ liệu ứng dụng hiện có." \
        "- Temporary output: $TMP_ROOT." \
        "- Temporary output: $TMP_ROOT." \
        "- Execution status: GENERATED."
        "- Execution status: GENERATED."
    printf '\n## Exact command\n\n```bash\n'
    printf '\n## Exact command\n\n```bash\n'
    sed '1d; /^# ==================== SETUP ====================$/,$p' "$TMP_ROOT/executed-command.sh"
    sed '1d; /^# ==================== SETUP ====================$/,$p' "$TMP_ROOT/executed-command.sh"
    printf '\n```\n'
    printf '\n```\n'
} > "$HISTORY"
} > "$HISTORY"


# ==================== MUTATE ====================
# ==================== MUTATE ====================
set +e
set +e
bash "$RUNNER" --project "$PROJECT_DIR" --install \
bash "$RUNNER" --project "$PROJECT_DIR" --install \
    > "$TMP_ROOT/install.output" 2>&1
    > "$TMP_ROOT/install.output" 2>&1
RUNNER_EXIT=$?
RUNNER_EXIT=$?
set -e
set -e


cat "$TMP_ROOT/install.output"
cat "$TMP_ROOT/install.output"


INSTALL_RESULT="$(sed -n 's/^INSTALL_RESULT=//p' "$TMP_ROOT/install.output" | tail -n 1)"
INSTALL_RESULT="$(sed -n 's/^INSTALL_RESULT=//p' "$TMP_ROOT/install.output" | tail -n 1)"
BUILD_RESULT="$(sed -n 's/^BUILD_RESULT=//p' "$TMP_ROOT/install.output" | tail -n 1)"
BUILD_RESULT="$(sed -n 's/^BUILD_RESULT=//p' "$TMP_ROOT/install.output" | tail -n 1)"


LAUNCH_RESULT="NOT_ATTEMPTED"
LAUNCH_RESULT="NOT_ATTEMPTED"
LAUNCH_EXIT=0
LAUNCH_EXIT=0


if [ "$INSTALL_RESULT" = "PASS" ]; then
if [ "$INSTALL_RESULT" = "PASS" ]; then
    set +e
    set +e
    adb shell monkey -p com.boszm 1 \
    adb shell monkey -p com.boszm 1 \
        > "$TMP_ROOT/launch.output" 2>&1
        > "$TMP_ROOT/launch.output" 2>&1
    LAUNCH_EXIT=$?
    LAUNCH_EXIT=$?
    set -e
    set -e


    cat "$TMP_ROOT/launch.output"
    cat "$TMP_ROOT/launch.output"


    if [ "$LAUNCH_EXIT" -eq 0 ]; then
    if [ "$LAUNCH_EXIT" -eq 0 ]; then
        LAUNCH_RESULT="PASS"
        LAUNCH_RESULT="PASS"
    else
    else
        LAUNCH_RESULT="FAIL"
        LAUNCH_RESULT="FAIL"
    fi
    fi
fi
fi


python3 - "$PROGRESS" "$HISTORY" "$SESSION" "$BUILD_RESULT" \
python3 - "$PROGRESS" "$HISTORY" "$SESSION" "$BUILD_RESULT" \
    "$INSTALL_RESULT" "$RUNNER_EXIT" "$LAUNCH_RESULT" "$LAUNCH_EXIT" <<'PY'
    "$INSTALL_RESULT" "$RUNNER_EXIT" "$LAUNCH_RESULT" "$LAUNCH_EXIT" <<'PY'
import os
import os
import sys
import sys
import tempfile
import tempfile
from pathlib import Path
from pathlib import Path
from datetime import datetime
from datetime import datetime


progress_path = Path(sys.argv[1])
progress_path = Path(sys.argv[1])
history_path = Path(sys.argv[2])
history_path = Path(sys.argv[2])
session = sys.argv[3]
session = sys.argv[3]
build_result = sys.argv[4] or "UNKNOWN"
build_result = sys.argv[4] or "UNKNOWN"
install_result = sys.argv[5] or "UNKNOWN"
install_result = sys.argv[5] or "UNKNOWN"
runner_exit = sys.argv[6]
runner_exit = sys.argv[6]
launch_result = sys.argv[7]
launch_result = sys.argv[7]
launch_exit = sys.argv[8]
launch_exit = sys.argv[8]
timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
timestamp = datetime.now().astimezone().isoformat(timespec="seconds")


def atomic_write(path, content):
def atomic_write(path, content):
    fd, temp_name = tempfile.mkstemp(
    fd, temp_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        prefix=f".{path.name}.",
        suffix=".new",
        suffix=".new",
        dir=str(path.parent)
        dir=str(path.parent)
    )
    )
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
        stream.write(content)
        stream.write(content)
        stream.flush()
        stream.flush()
        os.fsync(stream.fileno())
        os.fsync(stream.fileno())
    os.replace(temp_name, path)
    os.replace(temp_name, path)


progress = progress_path.read_text(encoding="utf-8")
progress = progress_path.read_text(encoding="utf-8")
progress += f"""
progress += f"""


## Tệp LOCAL — cài APK và mở ứng dụng — {session}
## Tệp LOCAL — cài APK và mở ứng dụng — {session}


- Completed: {timestamp}.
- Completed: {timestamp}.
- Build result: {build_result}.
- Build result: {build_result}.
- Install result: {install_result}.
- Install result: {install_result}.
- Runner exit: {runner_exit}.
- Runner exit: {runner_exit}.
- Install mode: `adb install -r`; không gỡ ứng dụng, không xóa dữ liệu hiện có.
- Install mode: `adb install -r`; không gỡ ứng dụng, không xóa dữ liệu hiện có.
- App launch result: {launch_result}.
- App launch result: {launch_result}.
- Launch exit: {launch_exit}.
- Launch exit: {launch_exit}.
- Runtime SAF interaction: NOT VERIFIED; cần người dùng thao tác chọn thư mục và duyệt nội dung.
- Runtime SAF interaction: NOT VERIFIED; cần người dùng thao tác chọn thư mục và duyệt nội dung.
- Command history: `artifacts/command-history/{session}.md`.
- Command history: `artifacts/command-history/{session}.md`.
"""
"""
atomic_write(progress_path, progress)
atomic_write(progress_path, progress)


history = history_path.read_text(encoding="utf-8")
history = history_path.read_text(encoding="utf-8")
history += f"""
history += f"""


## Execution result
## Execution result


- Completed: {timestamp}.
- Completed: {timestamp}.
- Build result: {build_result}.
- Build result: {build_result}.
- Install result: {install_result}.
- Install result: {install_result}.
- Runner exit: {runner_exit}.
- Runner exit: {runner_exit}.
- App launch result: {launch_result}.
- App launch result: {launch_result}.
- Launch exit: {launch_exit}.
- Launch exit: {launch_exit}.
- SAF runtime interaction: NOT VERIFIED.
- SAF runtime interaction: NOT VERIFIED.
"""
"""
atomic_write(history_path, history)
atomic_write(history_path, history)
PY
PY


# ==================== REPORT ====================
# ==================== REPORT ====================
printf '\n========== REPORT ==========\n'
printf '\n========== REPORT ==========\n'
printf 'SESSION=%s\n' "$SESSION"
printf 'SESSION=%s\n' "$SESSION"
printf 'CLOUD_BASELINE=%s\n' "$CLOUD_BASELINE"
printf 'CLOUD_BASELINE=%s\n' "$CLOUD_BASELINE"
printf 'LOCAL_BASELINE=%s\n' "$LOCAL_BASELINE"
printf 'LOCAL_BASELINE=%s\n' "$LOCAL_BASELINE"
printf 'BUILD_RESULT=%s\n' "${BUILD_RESULT:-UNKNOWN}"
printf 'BUILD_RESULT=%s\n' "${BUILD_RESULT:-UNKNOWN}"
printf 'INSTALL_RESULT=%s\n' "${INSTALL_RESULT:-UNKNOWN}"
printf 'INSTALL_RESULT=%s\n' "${INSTALL_RESULT:-UNKNOWN}"
printf 'RUNNER_EXIT=%s\n' "$RUNNER_EXIT"
printf 'RUNNER_EXIT=%s\n' "$RUNNER_EXIT"
printf 'APP_LAUNCH_RESULT=%s\n' "$LAUNCH_RESULT"
printf 'APP_LAUNCH_RESULT=%s\n' "$LAUNCH_RESULT"
printf 'APP_LAUNCH_EXIT=%s\n' "$LAUNCH_EXIT"
printf 'APP_LAUNCH_EXIT=%s\n' "$LAUNCH_EXIT"
printf 'APP_DATA_POLICY=KEEP_EXISTING_DATA\n'
printf 'APP_DATA_POLICY=KEEP_EXISTING_DATA\n'
printf 'BACKUP=NOT_REQUIRED\n'
printf 'BACKUP=NOT_REQUIRED\n'
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"


printf '\n--- TOUCHED FILES ---\n'
printf '\n--- TOUCHED FILES ---\n'
git -C "$GIT_ROOT" status -s
git -C "$GIT_ROOT" status -s


printf '\n--- APK SHA256 ---\n'
printf '\n--- APK SHA256 ---\n'
if [ -f "$APK" ]; then
if [ -f "$APK" ]; then
    sha256sum "$APK"
    sha256sum "$APK"
else
else
    printf 'APK_NOT_FOUND=%s\n' "$APK"
    printf 'APK_NOT_FOUND=%s\n' "$APK"
fi
fi


printf '\n--- PROGRESS AND HISTORY SHA256 ---\n'
printf '\n--- PROGRESS AND HISTORY SHA256 ---\n'
sha256sum "$PROGRESS" "$HISTORY"
sha256sum "$PROGRESS" "$HISTORY"


printf '\n--- GIT DIFF HEAD -- STAT ---\n'
printf '\n--- GIT DIFF HEAD -- STAT ---\n'
git -C "$GIT_ROOT" diff HEAD --stat
git -C "$GIT_ROOT" diff HEAD --stat
__ww_rc=$?
__ww_rc=$?
# Cleanup trace/trap
# Cleanup trace/trap
set +x 2>/dev/null || true
set +x 2>/dev/null || true
exec 10>&- 2>/dev/null || true
exec 10>&- 2>/dev/null || true
trap - DEBUG 2>/dev/null || true
trap - DEBUG 2>/dev/null || true
exit "$__ww_rc"
exit "$__ww_rc"

```


## Execution result

- Completed: 2026-12-29T07:58:14+07:00.
- Build result: PASS.
- Install result: PASS.
- Runner exit: 0.
- App launch result: PASS.
- Launch exit: 0.
- SAF runtime interaction: NOT VERIFIED.
