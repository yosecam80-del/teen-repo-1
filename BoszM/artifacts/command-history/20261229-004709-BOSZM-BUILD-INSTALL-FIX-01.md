# Command History: 20261229-004709-BOSZM-BUILD-INSTALL-FIX-01

- Session: 20261229-004709-BOSZM-BUILD-INSTALL-FIX-01
- Generated: 2026-12-29T00:47:09+07:00
- Objective: Sửa lỗi sinh lệnh Python và bổ sung tùy chọn --install cho BoszMbuild.
- Cloud baseline: yosecam80-del/teen-repo-1, branch main, commit d7658f1fb44280e6e54fba85d3221036252e7665.
- Local baseline: d7658f1fb44280e6e54fba85d3221036252e7665.
- Approved scope: BoszM/tools/BoszMbuild và BoszM/Progress.md.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261229-004709-BOSZM-BUILD-INSTALL-FIX-01.
- Temp: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-004709-BOSZM-BUILD-INSTALL-FIX-01.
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

SESSION="$(date +%Y%m%d-%H%M%S)-BOSZM-BUILD-INSTALL-FIX-01"
BASELINE="$(git -C "$GIT_ROOT" rev-parse HEAD)"
CLOUD_BASELINE="d7658f1fb44280e6e54fba85d3221036252e7665"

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
- Objective: Sửa lỗi sinh lệnh Python và bổ sung tùy chọn --install cho BoszMbuild.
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
import os
import sys
import tempfile
from pathlib import Path

runner_path = Path(sys.argv[1])
progress_path = Path(sys.argv[2])
session = sys.argv[3]

source = runner_path.read_text(encoding="utf-8")
progress = progress_path.read_text(encoding="utf-8")

def replace_once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"PATCH_STOP: {label}: expected 1 marker, found {count}")
    return text.replace(old, new, 1)

source = replace_once(
    source,
    "  --use-wrapper    Use project ./gradlew.\n"
    "  --help           Show help.",
    "  --use-wrapper    Use project ./gradlew.\n"
    "  --install        Install/update the verified APK using ADB.\n"
    "  --help           Show help.",
    "help option"
)

source = replace_once(
    source,
    "CHECK_ONLY=0\nTASKS=()",
    "CHECK_ONLY=0\nINSTALL_REQUEST=0\nTASKS=()",
    "install state"
)

source = replace_once(
    source,
    "        --use-wrapper)\n"
    "            USE_WRAPPER=1\n"
    "            shift\n"
    "            ;;",
    "        --use-wrapper)\n"
    "            USE_WRAPPER=1\n"
    "            shift\n"
    "            ;;\n"
    "        --install)\n"
    "            INSTALL_REQUEST=1\n"
    "            shift\n"
    "            ;;",
    "argument parser"
)

source = replace_once(
    source,
    "APK_COUNT=0\nAAB_COUNT=0\nVERIFY_FAIL=0",
    "APK_COUNT=0\nAAB_COUNT=0\nVERIFY_FAIL=0\nINSTALL_APK=''",
    "APK counters"
)

source = replace_once(
    source,
    "            *.apk)\n"
    "                APK_COUNT=$((APK_COUNT + 1))",
    "            *.apk)\n"
    "                APK_COUNT=$((APK_COUNT + 1))\n"
    "                INSTALL_APK=\"$artifact\"",
    "APK capture"
)

install_logic = r'''FINAL_EXIT="$RESULT_EXIT"
INSTALL_RESULT=NOT_REQUESTED
INSTALL_EXIT=0

if ((INSTALL_REQUEST)); then
    if [ "$RESULT" != "PASS" ]; then
        INSTALL_RESULT=SKIPPED_BUILD_NOT_PASS
        INSTALL_EXIT=6
    elif [ "$APK_COUNT" -ne 1 ]; then
        INSTALL_RESULT=FAIL_APK_COUNT_NOT_ONE
        INSTALL_EXIT=6
        printf 'INSTALL_ERROR=Expected exactly one APK, found %s\n' "$APK_COUNT"
    elif ! command -v adb >/dev/null 2>&1; then
        INSTALL_RESULT=FAIL_ADB_NOT_FOUND
        INSTALL_EXIT=6
        printf 'INSTALL_ERROR=ADB not found; no package was installed\n'
    else
        ADB_DEVICES="$(adb devices)" || ADB_DEVICES=""
        DEVICE_ROWS="$(printf '%s\n' "$ADB_DEVICES" | awk 'NR > 1 && NF >= 2 {print $1, $2}')"
        DEVICE_COUNT="$(printf '%s\n' "$DEVICE_ROWS" | awk 'NF {n++} END {print n+0}')"
        DEVICE_STATE="$(printf '%s\n' "$DEVICE_ROWS" | awk 'NF {print $2; exit}')"

        if [ "$DEVICE_COUNT" -ne 1 ] || [ "$DEVICE_STATE" != "device" ]; then
            INSTALL_RESULT=FAIL_DEVICE_NOT_READY
            INSTALL_EXIT=6
            printf 'INSTALL_ERROR=Require exactly one authorized ADB device\n'
            printf 'ADB_DEVICES:\n%s\n' "$ADB_DEVICES"
        else
            printf '\n--- ADB INSTALL/UPDATE ---\n'
            if adb install -r "$INSTALL_APK"; then
                INSTALL_RESULT=PASS
            else
                INSTALL_RESULT=FAIL
                INSTALL_EXIT=6
            fi
        fi
    fi

    if [ "$INSTALL_EXIT" -ne 0 ]; then
        FINAL_EXIT=6
    fi
fi

'''

summary_marker = "printf '\\n--- BUILD SUMMARY ---\\n'"
source = replace_once(
    source,
    summary_marker,
    install_logic + summary_marker,
    "install execution insertion"
)

build_log_marker = "printf 'BUILD_LOG=%s\\n' \"$BUILD_LOG\""
source = replace_once(
    source,
    build_log_marker,
    build_log_marker + "\n"
    "printf 'INSTALL_REQUEST=%s\\n' \"$INSTALL_REQUEST\"\n"
    "printf 'INSTALL_RESULT=%s\\n' \"$INSTALL_RESULT\"\n"
    "printf 'INSTALL_EXIT=%s\\n' \"$INSTALL_EXIT\"",
    "install summary fields"
)

source = replace_once(
    source,
    'exit "$RESULT_EXIT"',
    'exit "$FINAL_EXIT"',
    "final exit code"
)

progress_section = f"""

## Build runner: tùy chọn cài đặt cập nhật APK

- Session: {session}.
- Phạm vi: bổ sung tùy chọn `--install` cho `tools/BoszMbuild`.
- Luồng: build → xác minh APK → kiểm tra ADB/device → `adb install -r`.
- Chỉ cài khi build và APK verification PASS.
- Yêu cầu đúng một thiết bị ADB ở trạng thái `device`.
- Không tự cài ADB, không tự gỡ ứng dụng khi chữ ký không tương thích.
- `-r` yêu cầu cập nhật và giữ dữ liệu ứng dụng hiện có.
- Build result và install result được báo cáo độc lập.
- Runtime implementation status: chờ output Termux.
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
