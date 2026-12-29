# CTRL-1 | 20261230-000430-BOSZM-LOCAL-FILES-UI-RESTORE-FIX-01

- Timestamp: 2026-12-30T00:05:01+07:00.
- Objective: repair Lát 2 LocalFilesRoute UI regression and restore valid Kotlin source.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: 2f3ea74cdfdee0634744e1cbec01d15c29dd4329.
- Recovery source: fdd5e0f6545ebd964353a88904e3ed268aad394a.
- Continues: 20261229-234452-BOSZM-LOCAL-FILES-UI-RESTORE-01.
- Approved scope: LocalFilesRoute.kt, Progress.md, build and CTRL-1 history.
- Files touched:
  - android/app/src/main/java/com/boszm/app/LocalFilesRoute.kt
  - Progress.md
  - artifacts/command-history/20261230-000430-BOSZM-LOCAL-FILES-UI-RESTORE-FIX-01.md
- Preserved: App composition and LocalDocumentUseCases injection.
- Build result: PASS.
- Build exit: 0.
- Build output: /data/data/com.termux/files/home/None/tmp/BoszM/20261230-000430-BOSZM-LOCAL-FILES-UI-RESTORE-FIX-01/build-runner-output.log.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261230-000430-BOSZM-LOCAL-FILES-UI-RESTORE-FIX-01.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261230-000430-BOSZM-LOCAL-FILES-UI-RESTORE-FIX-01.
- Runtime UI behavior: NOT VERIFIED.
- State: GENERATED until execution output is received.

## Exact command payload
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

# ============================================================
# SETUP
# ============================================================

GIT_ROOT="$(git -C "$HOME/teen-repo-1" rev-parse --show-toplevel)"
SOURCE_ROOT="$(realpath "$GIT_ROOT/BoszM")"
ANDROID_ROOT="$(realpath "$SOURCE_ROOT/android")"
APP_ROOT="$SOURCE_ROOT/android/app/src/main/java/com/boszm/app"

ROUTE_REL="BoszM/android/app/src/main/java/com/boszm/app/LocalFilesRoute.kt"
ROUTE_FILE="$GIT_ROOT/$ROUTE_REL"
PROGRESS_FILE="$SOURCE_ROOT/Progress.md"
HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"

BASELINE="fdd5e0f6545ebd964353a88904e3ed268aad394a"
CLOUD_BASELINE="2f3ea74cdfdee0634744e1cbec01d15c29dd4329"

SESSION_ID="$(date +%Y%m%d-%H%M%S)-BOSZM-LOCAL-FILES-UI-RESTORE-FIX-01"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION_ID"
BACKUP_ROOT="$HOME/None/backup/BoszM/$SESSION_ID"
HISTORY_FILE="$HISTORY_DIR/$SESSION_ID.md"
BUILD_LOG="$TMP_ROOT/build-runner-output.log"

SCRIPT_PATH="${BASH_SOURCE[0]:-}"

mkdir -p "$TMP_ROOT" "$BACKUP_ROOT" "$HISTORY_DIR"

cp -p "$ROUTE_FILE" "$BACKUP_ROOT/LocalFilesRoute.kt"
cp -p "$PROGRESS_FILE" "$BACKUP_ROOT/Progress.md"

if [ -f "$SCRIPT_PATH" ]; then
    cp -p "$SCRIPT_PATH" "$TMP_ROOT/command-payload.sh"
fi

printf 'SESSION_ID=%s\n' "$SESSION_ID"
printf 'GIT_ROOT=%s\n' "$GIT_ROOT"
printf 'SOURCE_ROOT=%s\n' "$SOURCE_ROOT"
printf 'ANDROID_ROOT=%s\n' "$ANDROID_ROOT"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"
printf 'BACKUP_ROOT=%s\n' "$BACKUP_ROOT"

# ============================================================
# MUTATE
# ============================================================

git -C "$GIT_ROOT" show "$BASELINE:$ROUTE_REL" \
    > "$TMP_ROOT/LocalFilesRoute.base.kt"

awk '
$0 == "import com.boszm.core.application.storage.ListLocalStorageChildren" {
    print
    print "import com.boszm.core.application.storage.LocalDocumentUseCases"
    next
}
$0 == "fun LocalFilesRoute(" {
    print "@Suppress(\"UNUSED_PARAMETER\")"
    print
    next
}
$0 == "    onOpenFile: (LocalStorageEntry) -> Unit" {
    print "    onOpenFile: (LocalStorageEntry) -> Unit,"
    print "    localDocumentUseCases: LocalDocumentUseCases"
    next
}
{
    print
}
' "$TMP_ROOT/LocalFilesRoute.base.kt" > "$TMP_ROOT/LocalFilesRoute.kt"

ROUTE_TMP="$(mktemp "$APP_ROOT/.LocalFilesRoute.kt.$SESSION_ID.XXXXXX")"
cat "$TMP_ROOT/LocalFilesRoute.kt" > "$ROUTE_TMP"
mv -f "$ROUTE_TMP" "$ROUTE_FILE"

printf 'LOCAL_FILES_UI_RESTORED=APPLIED\n'

BUILD_RESULT="FAIL"
BUILD_EXIT=125

if bash "$SOURCE_ROOT/tools/BoszMbuild" --project "$ANDROID_ROOT" \
    > "$BUILD_LOG" 2>&1; then
    BUILD_RESULT="PASS"
    BUILD_EXIT=0
else
    BUILD_EXIT=$?
fi

printf 'BUILD_RESULT=%s\n' "$BUILD_RESULT"
printf 'BUILD_EXIT=%s\n' "$BUILD_EXIT"
printf 'BUILD_LOG=%s\n' "$BUILD_LOG"

PROGRESS_TMP="$(mktemp "$SOURCE_ROOT/.Progress.md.$SESSION_ID.XXXXXX")"
UPDATED_AT="$(date -Iseconds)"

awk -v stamp="$UPDATED_AT" '
$0 == "- Updated: $(date -Iseconds)." {
    print "- Updated: " stamp "."
    next
}
{
    print
}
' "$PROGRESS_FILE" > "$PROGRESS_TMP"

cat >> "$PROGRESS_TMP" <<PROGRESS_ENTRY

## $SESSION_ID - Repair Lát 2 LocalFilesRoute UI

- Cloud baseline: $CLOUD_BASELINE.
- Recovery source: $BASELINE, LocalFilesRoute.kt trước lần phục hồi UI lỗi.
- Continues: 20261229-234452-BOSZM-LOCAL-FILES-UI-RESTORE-01.
- Root cause: Perl substitution dùng s/// không có /e; biểu thức nối chuỗi Kotlin bị ghi nguyên văn vào source.
- Repair: phục hồi LocalFilesRoute từ recovery source sạch; gắn lại LocalDocumentUseCases import và parameter bằng awk.
- Restored: breadcrumb click navigation, search presentation, content heading, contextual loading text và blank display-name fallback.
- Preserved: App composition, BoszMAppContainer và MainActivity wiring.
- Domain, Application, adapters, Reader/Editor engine và dependencies: unchanged.
- Build command: bash BoszM/tools/BoszMbuild --project android/.
- Build result: $BUILD_RESULT.
- Build exit: $BUILD_EXIT.
- Build output: $BUILD_LOG.
- Backup: $BACKUP_ROOT.
- Temporary output: $TMP_ROOT.
- CTRL-1 history: artifacts/command-history/$SESSION_ID.md.
- Runtime UI behavior: NOT VERIFIED.
- Updated: $UPDATED_AT.
PROGRESS_ENTRY

mv -f "$PROGRESS_TMP" "$PROGRESS_FILE"

HISTORY_TMP="$(mktemp "$HISTORY_DIR/.$SESSION_ID.XXXXXX")"

{
    cat <<HISTORY_HEADER
# CTRL-1 | $SESSION_ID

- Timestamp: $UPDATED_AT.
- Objective: repair Lát 2 LocalFilesRoute UI regression and restore valid Kotlin source.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: $CLOUD_BASELINE.
- Recovery source: $BASELINE.
- Continues: 20261229-234452-BOSZM-LOCAL-FILES-UI-RESTORE-01.
- Approved scope: LocalFilesRoute.kt, Progress.md, build and CTRL-1 history.
- Files touched:
  - android/app/src/main/java/com/boszm/app/LocalFilesRoute.kt
  - Progress.md
  - artifacts/command-history/$SESSION_ID.md
- Preserved: App composition and LocalDocumentUseCases injection.
- Build result: $BUILD_RESULT.
- Build exit: $BUILD_EXIT.
- Build output: $BUILD_LOG.
- Backup: $BACKUP_ROOT.
- Temporary output: $TMP_ROOT.
- Runtime UI behavior: NOT VERIFIED.
- State: GENERATED until execution output is received.

## Exact command payload
HISTORY_HEADER

    if [ -f "$TMP_ROOT/command-payload.sh" ]; then
        cat "$TMP_ROOT/command-payload.sh"
    else
        printf '%s\n' 'Command payload file was not exposed by the execution runner.'
    fi
} > "$HISTORY_TMP"

mv -f "$HISTORY_TMP" "$HISTORY_FILE"

# ============================================================
# REPORT
# ============================================================

printf '\n===== REPORT: STATION RESULTS =====\n'
printf 'SETUP=PASS\n'
printf 'MUTATE_LOCAL_FILES_UI=PASS\n'
printf 'MUTATE_PROGRESS=PASS\n'
printf 'MUTATE_HISTORY=PASS\n'
printf 'BUILD_RESULT=%s\n' "$BUILD_RESULT"
printf 'BUILD_EXIT=%s\n' "$BUILD_EXIT"

printf '\n===== REPORT: FILES TOUCHED =====\n'
printf '%s\n' \
    "$ROUTE_FILE" \
    "$PROGRESS_FILE" \
    "$HISTORY_FILE"

printf '\n===== REPORT: BACKUP =====\n'
printf '%s\n' "$BACKUP_ROOT"

printf '\n===== REPORT: BUILD OUTPUT =====\n'
tail -n 60 "$BUILD_LOG" || true

printf '\n===== REPORT: SHA256 =====\n'
sha256sum \
    "$ROUTE_FILE" \
    "$PROGRESS_FILE" \
    "$HISTORY_FILE"

printf '\n===== REPORT: GIT STATUS =====\n'
git -C "$GIT_ROOT" status -s

printf '\n===== REPORT: DIFF STAT =====\n'
git -C "$GIT_ROOT" diff HEAD --stat

printf '\n===== FINAL RESULT =====\n'
printf 'SESSION_ID=%s\n' "$SESSION_ID"
printf 'BUILD_RESULT=%s\n' "$BUILD_RESULT"
printf 'BUILD_EXIT=%s\n' "$BUILD_EXIT"
printf 'HISTORY=%s\n' "$HISTORY_FILE"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"

exit "$BUILD_EXIT"
__ww_rc=$?
# Cleanup trace/trap
set +x 2>/dev/null || true
exec 10>&- 2>/dev/null || true
trap - DEBUG 2>/dev/null || true
exit "$__ww_rc"
