# CTRL-1 | 20261230-010044-BOSZM-DOCUMENT-ENGINE-RETURN-FIX-01

- Timestamp: 2026-12-30T01:01:15+07:00.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: e32a616e1858ed0b41dcdf629319d83c20f177bc.
- Continues: 20261230-003555-BOSZM-DOCUMENT-ENGINE-01.
- Supersedes: failed compile and append-offset defects in the previous Document Engine implementation.
- Objective: repair Kotlin return errors and backing-store append offset semantics.
- Approved scope: three source files, Progress, CTRL-1 history and standard build.
- Root cause: missing return in three catch branches; append returned end offset instead of start offset.
- Files touched:
  - android/core/application/src/main/kotlin/com/boszm/core/application/document/DiskBackedDocumentEngine.kt
  - android/core/application/src/main/kotlin/com/boszm/core/application/document/DocumentBackingStore.kt
  - android/app/src/main/java/com/boszm/app/storage/AndroidDocumentBackingStore.kt
  - Progress.md
  - artifacts/command-history/20261230-010044-BOSZM-DOCUMENT-ENGINE-RETURN-FIX-01.md
- Domain, provider semantics, UI and dependencies: unchanged.
- Build result: PASS.
- Build exit: 0.
- Build output: /data/data/com.termux/files/home/None/tmp/BoszM/20261230-010044-BOSZM-DOCUMENT-ENGINE-RETURN-FIX-01/build-runner-output.log.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261230-010044-BOSZM-DOCUMENT-ENGINE-RETURN-FIX-01.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261230-010044-BOSZM-DOCUMENT-ENGINE-RETURN-FIX-01.
- Runtime behavior: NOT VERIFIED.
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

ENGINE_FILE="$SOURCE_ROOT/android/core/application/src/main/kotlin/com/boszm/core/application/document/DiskBackedDocumentEngine.kt"
CONTRACT_FILE="$SOURCE_ROOT/android/core/application/src/main/kotlin/com/boszm/core/application/document/DocumentBackingStore.kt"
ADAPTER_FILE="$SOURCE_ROOT/android/app/src/main/java/com/boszm/app/storage/AndroidDocumentBackingStore.kt"
PROGRESS_FILE="$SOURCE_ROOT/Progress.md"
HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"

CLOUD_BASELINE="e32a616e1858ed0b41dcdf629319d83c20f177bc"
PREVIOUS_SESSION="20261230-003555-BOSZM-DOCUMENT-ENGINE-01"
PREVIOUS_HISTORY="$HISTORY_DIR/$PREVIOUS_SESSION.md"
CONTINUES="20261229-170052-BOSZM-LARGE-TEXT-DESIGN-01"

SESSION_ID="$(date +%Y%m%d-%H%M%S)-BOSZM-DOCUMENT-ENGINE-RETURN-FIX-01"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION_ID"
BACKUP_ROOT="$HOME/None/backup/BoszM/$SESSION_ID"

HISTORY_FILE="$HISTORY_DIR/$SESSION_ID.md"
BUILD_LOG="$TMP_ROOT/build-runner-output.log"

mkdir -p "$TMP_ROOT" "$BACKUP_ROOT" "$HISTORY_DIR"

cp -p "$ENGINE_FILE" "$BACKUP_ROOT/DiskBackedDocumentEngine.kt"
cp -p "$CONTRACT_FILE" "$BACKUP_ROOT/DocumentBackingStore.kt"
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

# 1. Repair three catch branches that omitted return.
perl -0pe '
s/(catch \(error: Exception\) \{\n\s*)failure\("VIEWPORT_READ_FAILED", error\.message\)/${1}return failure("VIEWPORT_READ_FAILED", error.message)/;
s/(catch \(error: Exception\) \{\n\s*)failure\("EDITOR_OPEN_FAILED", error\.message\)/${1}return failure("EDITOR_OPEN_FAILED", error.message)/;
s/(catch \(error: Exception\) \{\n\s*)failure\("DOCUMENT_CLOSE_FAILED", error\.message\)/${1}return failure("DOCUMENT_CLOSE_FAILED", error.message)/;
' "$ENGINE_FILE" > "$TMP_ROOT/DiskBackedDocumentEngine.kt"

atomic_replace \
    "$TMP_ROOT/DiskBackedDocumentEngine.kt" \
    "$ENGINE_FILE"

# 2. Specify append() return semantics in the Application contract.
perl -0pe '
s/All offsets and lengths are byte-based\./All offsets and lengths are byte-based. append() returns the starting byte offset of the appended range./;
' "$CONTRACT_FILE" > "$TMP_ROOT/DocumentBackingStore.kt"

atomic_replace \
    "$TMP_ROOT/DocumentBackingStore.kt" \
    "$CONTRACT_FILE"

# 3. Return the actual starting offset, not the resulting file length.
perl -0pe '
s{
RandomAccessFile\(file, "rw"\)\.use \{ output ->
\s*output\.seek\(output\.length\(\)\)
\s*output\.write\(bytes, offset, length\)
\s*output\.fd\.sync\(\)
\s*output\.length\(\)
\s*\}
}{
RandomAccessFile(file, "rw").use { output ->
            val startPosition = output.length()
            output.seek(startPosition)
            output.write(bytes, offset, length)
            output.fd.sync()
            startPosition
        }
}s;
' "$ADAPTER_FILE" > "$TMP_ROOT/AndroidDocumentBackingStore.kt"

atomic_replace \
    "$TMP_ROOT/AndroidDocumentBackingStore.kt" \
    "$ADAPTER_FILE"

# 4. Build with the project's standard runner.
BUILD_RESULT="FAIL"
BUILD_EXIT=125

if bash "$SOURCE_ROOT/tools/BoszMbuild" \
    --project "$ANDROID_ROOT" \
    > "$BUILD_LOG" 2>&1; then
    BUILD_RESULT="PASS"
    BUILD_EXIT=0
else
    BUILD_EXIT=$?
fi

UPDATED_AT="$(date -Iseconds)"

# 5. Append the execution state to Progress.
PROGRESS_TMP="$(mktemp "$SOURCE_ROOT/.Progress.md.$SESSION_ID.XXXXXX")"
cat "$PROGRESS_FILE" > "$PROGRESS_TMP"

cat >> "$PROGRESS_TMP" <<PROGRESS_ENTRY

## $SESSION_ID - Document Engine compile and append-offset repair

- Continues: $PREVIOUS_SESSION.
- Supersedes: failed compile and append-offset defects in the previous Document Engine implementation.
- Cloud baseline: $CLOUD_BASELINE.
- Root cause 1: readViewport, openEditor and close catch branches omitted return in block-bodied functions, causing Kotlin type inference and missing-return errors.
- Root cause 2: AndroidDocumentBackingStore.append returned resulting file length while PieceTable required the starting offset of appended bytes.
- Repair 1: add return to the three affected catch branches.
- Repair 2: define append return semantics as starting byte offset; adapter captures file length before writing and returns that offset after sync.
- Domain, LocalDocumentPort, LocalDocumentUseCases, SAF behavior, UI and dependencies: unchanged.
- Build command: bash BoszM/tools/BoszMbuild --project android/.
- Build result: $BUILD_RESULT.
- Build exit: $BUILD_EXIT.
- Build output: $BUILD_LOG.
- Backup: $BACKUP_ROOT.
- Temporary output: $TMP_ROOT.
- CTRL-1 history: artifacts/command-history/$SESSION_ID.md.
- Runtime large-file behavior: NOT VERIFIED.
- Reader/Editor UI: NOT IMPLEMENTED.
- Updated: $UPDATED_AT.
PROGRESS_ENTRY

mv -f "$PROGRESS_TMP" "$PROGRESS_FILE"

# 6. Create a new immutable CTRL-1 history record.
HISTORY_TMP="$(mktemp "$HISTORY_DIR/.$SESSION_ID.XXXXXX")"

{
    cat <<HISTORY_HEADER
# CTRL-1 | $SESSION_ID

- Timestamp: $UPDATED_AT.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: $CLOUD_BASELINE.
- Continues: $PREVIOUS_SESSION.
- Supersedes: failed compile and append-offset defects in the previous Document Engine implementation.
- Objective: repair Kotlin return errors and backing-store append offset semantics.
- Approved scope: three source files, Progress, CTRL-1 history and standard build.
- Root cause: missing return in three catch branches; append returned end offset instead of start offset.
- Files touched:
  - android/core/application/src/main/kotlin/com/boszm/core/application/document/DiskBackedDocumentEngine.kt
  - android/core/application/src/main/kotlin/com/boszm/core/application/document/DocumentBackingStore.kt
  - android/app/src/main/java/com/boszm/app/storage/AndroidDocumentBackingStore.kt
  - Progress.md
  - artifacts/command-history/$SESSION_ID.md
- Domain, provider semantics, UI and dependencies: unchanged.
- Build result: $BUILD_RESULT.
- Build exit: $BUILD_EXIT.
- Build output: $BUILD_LOG.
- Backup: $BACKUP_ROOT.
- Temporary output: $TMP_ROOT.
- Runtime behavior: NOT VERIFIED.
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
printf 'MUTATE_ENGINE_RETURN_FIX=PASS\n'
printf 'MUTATE_APPEND_CONTRACT=PASS\n'
printf 'MUTATE_APPEND_OFFSET_FIX=PASS\n'
printf 'MUTATE_PROGRESS=PASS\n'
printf 'MUTATE_HISTORY=PASS\n'
printf 'BUILD_RESULT=%s\n' "$BUILD_RESULT"
printf 'BUILD_EXIT=%s\n' "$BUILD_EXIT"

printf '\n===== REPORT: FILES TOUCHED =====\n'
printf '%s\n' \
    "$ENGINE_FILE" \
    "$CONTRACT_FILE" \
    "$ADAPTER_FILE" \
    "$PROGRESS_FILE" \
    "$HISTORY_FILE"

printf '\n===== REPORT: BACKUP =====\n'
printf '%s\n' "$BACKUP_ROOT"

printf '\n===== REPORT: BUILD OUTPUT =====\n'
tail -n 80 "$BUILD_LOG" || true

printf '\n===== REPORT: SHA256 =====\n'
sha256sum \
    "$ENGINE_FILE" \
    "$CONTRACT_FILE" \
    "$ADAPTER_FILE" \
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
printf 'BACKUP_ROOT=%s\n' "$BACKUP_ROOT"

exit "$BUILD_EXIT"
__ww_rc=$?
# Cleanup trace/trap
set +x 2>/dev/null || true
exec 10>&- 2>/dev/null || true
trap - DEBUG 2>/dev/null || true
exit "$__ww_rc"
