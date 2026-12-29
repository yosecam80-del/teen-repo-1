# Command History: 20261229-071638-BOSZM-HOME-INSETS-FIX-01

- Session: 20261229-071638-BOSZM-HOME-INSETS-FIX-01
- Generated: 2026-12-29T07:16:38+07:00
- Objective: Sửa vùng an toàn system bars để Home không đè status bar và navigation bar.
- Cloud baseline: yosecam80-del/teen-repo-1, branch main, commit 3aa4d7023a96137ed6b93715487049dc2cc2fb9a.
- Local baseline: 3aa4d7023a96137ed6b93715487049dc2cc2fb9a.
- Scope: MainActivity.kt, Progress.md, command-history.
- Repair: bọc NavHost bằng Surface toàn màn hình và Box.safeDrawingPadding().
- Preserve: status bar, đồng hồ, pin, navigation bar; không bật fullscreen.
- Build/install: build, APK verification, adb install -r, mở lại com.boszm.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261229-071638-BOSZM-HOME-INSETS-FIX-01.
- Temp: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-071638-BOSZM-HOME-INSETS-FIX-01.
- Status: PASS.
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
MAIN_ACTIVITY="$SOURCE_ROOT/android/app/src/main/java/com/boszm/app/MainActivity.kt"
RUNNER="$SOURCE_ROOT/tools/BoszMbuild"
PROGRESS="$SOURCE_ROOT/Progress.md"
HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"

SESSION="$(date +%Y%m%d-%H%M%S)-BOSZM-HOME-INSETS-FIX-01"
BASELINE="$(git -C "$GIT_ROOT" rev-parse HEAD)"
CLOUD_BASELINE="3aa4d7023a96137ed6b93715487049dc2cc2fb9a"

HISTORY="$HISTORY_DIR/$SESSION.md"
BACKUP_ROOT="$HOME/None/backup/BoszM/$SESSION"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION"
RUN_OUTPUT="$TMP_ROOT/build-install.output"
LAUNCH_OUTPUT="$TMP_ROOT/home-launch.output"

mkdir -p "$HISTORY_DIR" "$BACKUP_ROOT" "$TMP_ROOT"

# ==================== MUTATE ====================
{
    cat <<META
# Command History: $SESSION

- Session: $SESSION
- Generated: $(date -Iseconds)
- Objective: Sửa vùng an toàn system bars để Home không đè status bar và navigation bar.
- Cloud baseline: yosecam80-del/teen-repo-1, branch main, commit $CLOUD_BASELINE.
- Local baseline: $BASELINE.
- Scope: MainActivity.kt, Progress.md, command-history.
- Repair: bọc NavHost bằng Surface toàn màn hình và Box.safeDrawingPadding().
- Preserve: status bar, đồng hồ, pin, navigation bar; không bật fullscreen.
- Build/install: build, APK verification, adb install -r, mở lại com.boszm.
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

python3 - "$MAIN_ACTIVITY" "$TMP_ROOT" <<'PY'
import os
import sys
import tempfile
from pathlib import Path

path = Path(sys.argv[1])
tmp_root = Path(sys.argv[2])
source = path.read_text(encoding="utf-8")

source = source.replace(
    "import androidx.activity.ComponentActivity\n",
    """import androidx.activity.ComponentActivity
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.ui.Modifier
"""
)

old = """        setContent {
            BoszMTheme {
                val navController = rememberNavController()
                BoszMNavigation(navController)
            }
        }"""

new = """        setContent {
            BoszMTheme {
                val navController = rememberNavController()

                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = MaterialTheme.colorScheme.background
                ) {
                    Box(
                        modifier = Modifier
                            .fillMaxSize()
                            .safeDrawingPadding()
                    ) {
                        BoszMNavigation(navController)
                    }
                }
            }
        }"""

source = source.replace(old, new)

fd, temp_name = tempfile.mkstemp(
    prefix=".MainActivity.kt.",
    suffix=".new",
    dir=str(path.parent)
)
with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
    stream.write(source)
    stream.flush()
    os.fsync(stream.fileno())
os.replace(temp_name, path)
PY

printf '\n========== BUILD + INSTALL ==========\n'
printf 'SESSION=%s\n' "$SESSION"
printf 'PROJECT_DIR=%s\n' "$PROJECT_DIR"

set +e
bash "$RUNNER" --project "$PROJECT_DIR" --install > "$RUN_OUTPUT" 2>&1
RUNNER_EXIT=$?
set -e

cat "$RUN_OUTPUT"

BUILD_RESULT="$(sed -n 's/^BUILD_RESULT=//p' "$RUN_OUTPUT" | tail -n 1)"
INSTALL_RESULT="$(sed -n 's/^INSTALL_RESULT=//p' "$RUN_OUTPUT" | tail -n 1)"

LAUNCH_RESULT=NOT_ATTEMPTED
LAUNCH_EXIT=0

if [ "$INSTALL_RESULT" = "PASS" ]; then
    set +e
    adb shell monkey -p com.boszm 1 > "$LAUNCH_OUTPUT" 2>&1
    LAUNCH_EXIT=$?
    set -e

    cat "$LAUNCH_OUTPUT"

    if [ "$LAUNCH_EXIT" -eq 0 ]; then
        LAUNCH_RESULT=PASS
    else
        LAUNCH_RESULT=FAIL
    fi
fi

if [ "$RUNNER_EXIT" -eq 0 ] &&
   [ "$BUILD_RESULT" = "PASS" ] &&
   [ "$INSTALL_RESULT" = "PASS" ] &&
   [ "$LAUNCH_RESULT" = "PASS" ]; then
    EXECUTION_STATE=PASS
else
    EXECUTION_STATE=FAIL
fi

python3 - "$PROGRESS" "$HISTORY" "$RUN_OUTPUT" "$LAUNCH_OUTPUT" "$SESSION" "$EXECUTION_STATE" "$RUNNER_EXIT" "$BUILD_RESULT" "$INSTALL_RESULT" "$LAUNCH_RESULT" "$LAUNCH_EXIT" <<'PY'
import os
import sys
import tempfile
from pathlib import Path
from datetime import datetime

progress_path = Path(sys.argv[1])
history_path = Path(sys.argv[2])
run_output_path = Path(sys.argv[3])
launch_output_path = Path(sys.argv[4])

session, state, runner_exit, build_result, install_result, launch_result, launch_exit = sys.argv[5:12]

def atomic_write(path, content):
    fd, temp_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".new",
        dir=str(path.parent)
    )
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
        stream.write(content)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp_name, path)

timestamp = datetime.now().astimezone().isoformat(timespec="seconds")

history = history_path.read_text(encoding="utf-8")
history = history.replace(
    "- Status: GENERATED.",
    f"- Status: {state}.",
    1
)
history += f"""

## Execution result

- Completed: {timestamp}.
- Overall status: {state}.
- Runner exit: {runner_exit}.
- BUILD_RESULT: {build_result or "UNKNOWN"}.
- INSTALL_RESULT: {install_result or "UNKNOWN"}.
- HOME_LAUNCH_RESULT: {launch_result}.
- HOME_LAUNCH_EXIT: {launch_exit}.
- Build/install output: {run_output_path}.
- Launch output: {launch_output_path if launch_output_path.exists() else "NOT_CREATED"}.
"""
atomic_write(history_path, history)

progress = progress_path.read_text(encoding="utf-8")
progress = progress.replace(
    "- Build production gần nhất: PASS, phiên `20261229-005940-BOSZM-PROGRESS-BUILD-01`.",
    f"- Build production gần nhất: {build_result or 'UNKNOWN'}, phiên `{session}`."
)
progress += f"""

## Home system bars insets repair — {session}

- Root cause from Cloud source: MainActivity chưa áp dụng system window insets cho NavHost.
- Repair: Surface phủ nền toàn màn hình; Box.safeDrawingPadding() giới hạn vùng nội dung an toàn.
- Status bar và navigation bar không bị ẩn.
- Build result: {build_result or "UNKNOWN"}.
- Install result: {install_result or "UNKNOWN"}.
- Home launch result: {launch_result}.
- Runner exit: {runner_exit}.
- Home launch exit: {launch_exit}.
- Runtime visual inspection: chờ ảnh màn hình sau cập nhật.
- Source: android/app/src/main/java/com/boszm/app/MainActivity.kt.
- Command history: artifacts/command-history/{session}.md.
"""
atomic_write(progress_path, progress)
PY

# ==================== REPORT ====================
printf '\n========== REPORT ==========\n'
printf 'SESSION=%s\n' "$SESSION"
printf 'CLOUD_BASELINE=%s\n' "$CLOUD_BASELINE"
printf 'LOCAL_BASELINE=%s\n' "$BASELINE"
printf 'EXECUTION_STATE=%s\n' "$EXECUTION_STATE"
printf 'BUILD_RESULT=%s\n' "${BUILD_RESULT:-UNKNOWN}"
printf 'INSTALL_RESULT=%s\n' "${INSTALL_RESULT:-UNKNOWN}"
printf 'HOME_LAUNCH_RESULT=%s\n' "$LAUNCH_RESULT"
printf 'RUNNER_EXIT=%s\n' "$RUNNER_EXIT"
printf 'HOME_LAUNCH_EXIT=%s\n' "$LAUNCH_EXIT"
printf 'BACKUP_ROOT=%s\n' "$BACKUP_ROOT"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"

printf '\n--- TOUCHED FILES ---\n'
printf '%s\n' "$MAIN_ACTIVITY" "$PROGRESS" "$HISTORY"

printf '\n--- SHA256 ---\n'
sha256sum "$MAIN_ACTIVITY" "$PROGRESS" "$HISTORY" "$RUN_OUTPUT"
if [ -f "$LAUNCH_OUTPUT" ]; then
    sha256sum "$LAUNCH_OUTPUT"
fi

printf '\n--- GIT STATUS -s ---\n'
git -C "$GIT_ROOT" status -s

printf '\n--- GIT DIFF HEAD -- STAT ---\n'
git -C "$GIT_ROOT" diff HEAD --stat

if [ "$EXECUTION_STATE" = "PASS" ]; then
    exit 0
else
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

- Completed: 2026-12-29T07:17:06+07:00.
- Overall status: PASS.
- Runner exit: 0.
- BUILD_RESULT: PASS.
- INSTALL_RESULT: PASS.
- HOME_LAUNCH_RESULT: PASS.
- HOME_LAUNCH_EXIT: 0.
- Build/install output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-071638-BOSZM-HOME-INSETS-FIX-01/build-install.output.
- Launch output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-071638-BOSZM-HOME-INSETS-FIX-01/home-launch.output.
