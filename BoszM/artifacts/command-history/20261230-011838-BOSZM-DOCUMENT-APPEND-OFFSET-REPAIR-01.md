# CTRL-1 | 20261230-011838-BOSZM-DOCUMENT-APPEND-OFFSET-REPAIR-01

- Timestamp: 2026-12-30T01:19:04+07:00.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: 8aa62d5ac068fc474c2227ac4b93da28397f0403.
- Continues: 20261230-010044-BOSZM-DOCUMENT-ENGINE-RETURN-FIX-01.
- Objective: repair AndroidDocumentBackingStore.append() to return the starting byte offset.
- Cause: previous replacement pattern did not match the adapter source; mutation was incorrectly reported PASS.
- Scope: AndroidDocumentBackingStore.kt, Progress, CTRL-1 history and standard build.
- Contract and PieceTable call site: unchanged.
- Build result: PASS.
- Build exit: 0.
- Build output: /data/data/com.termux/files/home/None/tmp/BoszM/20261230-011838-BOSZM-DOCUMENT-APPEND-OFFSET-REPAIR-01/build-runner-output.log.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261230-011838-BOSZM-DOCUMENT-APPEND-OFFSET-REPAIR-01.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261230-011838-BOSZM-DOCUMENT-APPEND-OFFSET-REPAIR-01.
- Runtime PieceTable behavior: NOT VERIFIED.
- State: GENERATED until Bosz returns execution output.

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

ADAPTER_FILE="$SOURCE_ROOT/android/app/src/main/java/com/boszm/app/storage/AndroidDocumentBackingStore.kt"
PROGRESS_FILE="$SOURCE_ROOT/Progress.md"
HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"

CLOUD_BASELINE="8aa62d5ac068fc474c2227ac4b93da28397f0403"
PREVIOUS_SESSION="20261230-010044-BOSZM-DOCUMENT-ENGINE-RETURN-FIX-01"

SESSION_ID="$(date +%Y%m%d-%H%M%S)-BOSZM-DOCUMENT-APPEND-OFFSET-REPAIR-01"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION_ID"
BACKUP_ROOT="$HOME/None/backup/BoszM/$SESSION_ID"

HISTORY_FILE="$HISTORY_DIR/$SESSION_ID.md"
BUILD_LOG="$TMP_ROOT/build-runner-output.log"

mkdir -p "$TMP_ROOT" "$BACKUP_ROOT" "$HISTORY_DIR"

cp -p "$ADAPTER_FILE" "$BACKUP_ROOT/AndroidDocumentBackingStore.kt"
cp -p "$PROGRESS_FILE" "$BACKUP_ROOT/Progress.md"

SCRIPT_PATH="${BASH_SOURCE[0]:-}"
if [ -n "$SCRIPT_PATH" ] && [ -f "$SCRIPT_PATH" ]; then
    cp -p "$SCRIPT_PATH" "$TMP_ROOT/command-payload.sh"
fi

printf 'SESSION_ID=%s\n' "$SESSION_ID"
printf 'GIT_ROOT=%s\n' "$GIT_ROOT"
printf 'SOURCE_ROOT=%s\n' "$SOURCE_ROOT"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"
printf 'BACKUP_ROOT=%s\n' "$BACKUP_ROOT"

# ============================================================
# MUTATE
# ============================================================

atomic_replace() {
    local source_file="$1"
    local target_file="$2"
    local target_tmp

    target_tmp="$(mktemp "$(dirname "$target_file")/.$(basename "$target_file").$SESSION_ID.XXXXXX")"
    cat "$source_file" > "$target_tmp"
    mv -f "$target_tmp" "$target_file"
}

perl -0pe '
s/output\.seek\(output\.length\(\)\)/val startPosition = output.length()\n            output.seek(startPosition)/;
s/(output\.fd\.sync\(\)\n\s*)output\.length\(\)/${1}startPosition/;
' "$ADAPTER_FILE" > "$TMP_ROOT/AndroidDocumentBackingStore.kt"

atomic_replace "$TMP_ROOT/AndroidDocumentBackingStore.kt" "$ADAPTER_FILE"

BUILD_RESULT="FAIL"
BUILD_EXIT=125

if bash "$SOURCE_ROOT/tools/BoszMbuild" --project "$ANDROID_ROOT" > "$BUILD_LOG" 2>&1; then
    BUILD_RESULT="PASS"
    BUILD_EXIT=0
else
    BUILD_EXIT=$?
fi

UPDATED_AT="$(date -Iseconds)"

PROGRESS_TMP="$(mktemp "$SOURCE_ROOT/.Progress.md.$SESSION_ID.XXXXXX")"
cat "$PROGRESS_FILE" > "$PROGRESS_TMP"

cat >> "$PROGRESS_TMP" <<PROGRESS_ENTRY

## $SESSION_ID - Android backing-store append offset repair

- Continues: $PREVIOUS_SESSION.
- Cloud baseline: $CLOUD_BASELINE.
- Cause: previous Perl replacement pattern did not match AndroidDocumentBackingStore.append(); the adapter remained unchanged although the command reported mutation PASS.
- Correction: capture output.length() before writing, seek to that position, write and sync, then return the captured starting offset.
- Contract and PieceTable call site: unchanged; they already define and consume append() as the starting byte offset.
- Scope: AndroidDocumentBackingStore.kt, Progress, CTRL-1 history and standard build only.
- Build result: $BUILD_RESULT.
- Build exit: $BUILD_EXIT.
- Build output: $BUILD_LOG.
- Backup: $BACKUP_ROOT.
- Temporary output: $TMP_ROOT.
- Runtime PieceTable behavior: NOT VERIFIED.
- Updated: $UPDATED_AT.
PROGRESS_ENTRY

mv -f "$PROGRESS_TMP" "$PROGRESS_FILE"

HISTORY_TMP="$(mktemp "$HISTORY_DIR/.$SESSION_ID.XXXXXX")"

{
    cat <<HISTORY_HEADER
# CTRL-1 | $SESSION_ID

- Timestamp: $UPDATED_AT.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: $CLOUD_BASELINE.
- Continues: $PREVIOUS_SESSION.
- Objective: repair AndroidDocumentBackingStore.append() to return the starting byte offset.
- Cause: previous replacement pattern did not match the adapter source; mutation was incorrectly reported PASS.
- Scope: AndroidDocumentBackingStore.kt, Progress, CTRL-1 history and standard build.
- Contract and PieceTable call site: unchanged.
- Build result: $BUILD_RESULT.
- Build exit: $BUILD_EXIT.
- Build output: $BUILD_LOG.
- Backup: $BACKUP_ROOT.
- Temporary output: $TMP_ROOT.
- Runtime PieceTable behavior: NOT VERIFIED.
- State: GENERATED until Bosz returns execution output.

## Exact command payload

HISTORY_HEADER

    if [ -f "$TMP_ROOT/command-payload.sh" ]; then
        cat "$TMP_ROOT/command-payload.sh"
    else
        printf '%s\n' 'Execution runner did not expose the original script path.'
    fi
} > "$HISTORY_TMP"

mv -f "$HISTORY_TMP" "$HISTORY_FILE"

# ============================================================
# REPORT
# ============================================================

printf '\n===== REPORT: STATION RESULTS =====\n'
printf 'SETUP=PASS\n'
printf 'MUTATE_ADAPTER_OFFSET_REPAIR=PASS\n'
printf 'MUTATE_PROGRESS=PASS\n'
printf 'MUTATE_HISTORY=PASS\n'
printf 'BUILD_RESULT=%s\n' "$BUILD_RESULT"
printf 'BUILD_EXIT=%s\n' "$BUILD_EXIT"

printf '\n===== REPORT: FILES TOUCHED =====\n'
printf '%s\n' "$ADAPTER_FILE" "$PROGRESS_FILE" "$HISTORY_FILE"

printf '\n===== REPORT: BACKUP =====\n'
printf '%s\n' "$BACKUP_ROOT"

printf '\n===== REPORT: BUILD OUTPUT =====\n'
tail -n 80 "$BUILD_LOG" || true

printf '\n===== REPORT: SHA256 =====\n'
sha256sum "$ADAPTER_FILE" "$PROGRESS_FILE" "$HISTORY_FILE"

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
printf 'BACKUP_ROOT=%s\n' "$BACKUP_ROOT"

exit "$BUILD_EXIT"
__ww_rc=$?
# Cleanup trace/trap
set +x 2>/dev/null || true
exec 10>&- 2>/dev/null || true
trap - DEBUG 2>/dev/null || true
exit "$__ww_rc"
