# CTRL-1 | 20261229-213047-BOSZM-BUILD-INSTALL-UI-01

- Timestamp: 2026-12-29T21:31:04+07:00.
- Objective: build and install verified BoszM debug APK for Home UI inspection.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: 263440f476a5d043c0187a06cadbcb380f8f1406.
- Continues: 20261229-211401-BOSZM-BUILD-RUNNER-01.md.
- Approved scope: close previous build execution record and run build plus APK installation.
- Previous build session: 20261229-211401-BOSZM-BUILD-RUNNER-01.
- Previous build result: PASS, Gradle exit 0, APK verification PASS, APK count 1.
- Previous APK SHA256: 68e69b3ed0ee5fa749908ac8499f2163cdfc5a29c90f46c04c7b9dffae1bd20c.
- Runner: BoszM/tools/BoszMbuild.
- Exact invocation: bash BoszM/tools/BoszMbuild --project android/ --install.
- Build result: PASS.
- Gradle exit: 0.
- APK count: 1.
- APK verification: PASS | /data/data/com.termux/files/home/teen-repo-1/BoszM/android/app/build/outputs/apk/debug/app-debug.apk.
- APK SHA256: 68e69b3ed0ee5fa749908ac8499f2163cdfc5a29c90f46c04c7b9dffae1bd20c.
- Install result: PASS.
- Install exit: 0.
- Runner exit: 0.
- Runner output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-213047-BOSZM-BUILD-INSTALL-UI-01/build-install-output.log.
- UI launch and visual inspection: NOT PERFORMED; awaiting manual device inspection.
- Source files changed: NONE.
- Dependencies changed: NONE.
- Backup: NOT_REQUIRED.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-213047-BOSZM-BUILD-INSTALL-UI-01.
- State: GENERATED until Bosz returns execution output.

## Exact executed payload

```bash
set -Eeuo pipefail

printf '%s\n' '===== SETUP ====='

GIT_ROOT="$(realpath "$HOME/teen-repo-1")"
SOURCE_ROOT="$(realpath "$GIT_ROOT/BoszM")"
ANDROID_ROOT="$(realpath "$SOURCE_ROOT/android")"
BUILD_RUNNER="$SOURCE_ROOT/tools/BoszMbuild"
PROGRESS_FILE="$SOURCE_ROOT/Progress.md"
HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"

SESSION_ID="$(date +%Y%m%d-%H%M%S)-BOSZM-BUILD-INSTALL-UI-01"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION_ID"
RUN_LOG="$TMP_ROOT/build-install-output.log"
HISTORY_FILE="$HISTORY_DIR/$SESSION_ID.md"

mkdir -p "$TMP_ROOT" "$HISTORY_DIR"

printf 'SESSION_ID=%s\n' "$SESSION_ID"
printf 'GIT_ROOT=%s\n' "$GIT_ROOT"
printf 'SOURCE_ROOT=%s\n' "$SOURCE_ROOT"
printf 'ANDROID_ROOT=%s\n' "$ANDROID_ROOT"
printf 'BUILD_RUNNER=%s\n' "$BUILD_RUNNER"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"

printf '\n%s\n' '===== MUTATE: BUILD AND INSTALL ====='

set +e
bash "$BUILD_RUNNER" --project "$ANDROID_ROOT" --install 2>&1 | tee "$RUN_LOG"
PIPE_STATUS=("${PIPESTATUS[@]}")
set -e

RUNNER_EXIT="${PIPE_STATUS[0]}"
TEE_EXIT="${PIPE_STATUS[1]}"

BUILD_RESULT="$(sed -n 's/^BUILD_RESULT=//p' "$RUN_LOG" | tail -n 1)"
GRADLE_EXIT="$(sed -n 's/^GRADLE_EXIT=//p' "$RUN_LOG" | tail -n 1)"
APK_COUNT="$(sed -n 's/^APK_COUNT=//p' "$RUN_LOG" | tail -n 1)"
APK_VERIFY="$(sed -n 's/^APK_VERIFY=//p' "$RUN_LOG" | tail -n 1)"
INSTALL_RESULT="$(sed -n 's/^INSTALL_RESULT=//p' "$RUN_LOG" | tail -n 1)"
INSTALL_EXIT="$(sed -n 's/^INSTALL_EXIT=//p' "$RUN_LOG" | tail -n 1)"
APK_SHA256="$(awk '/^[0-9a-f]{64}  .*\.apk$/ {print $1; exit}' "$RUN_LOG")"

BUILD_RESULT="${BUILD_RESULT:-UNKNOWN}"
GRADLE_EXIT="${GRADLE_EXIT:-UNKNOWN}"
APK_COUNT="${APK_COUNT:-UNKNOWN}"
APK_VERIFY="${APK_VERIFY:-NOT_REPORTED}"
INSTALL_RESULT="${INSTALL_RESULT:-UNKNOWN}"
INSTALL_EXIT="${INSTALL_EXIT:-UNKNOWN}"
APK_SHA256="${APK_SHA256:-NOT_REPORTED}"

printf '\nRUNNER_EXIT=%s\n' "$RUNNER_EXIT"
printf 'BUILD_RESULT=%s\n' "$BUILD_RESULT"
printf 'GRADLE_EXIT=%s\n' "$GRADLE_EXIT"
printf 'APK_COUNT=%s\n' "$APK_COUNT"
printf 'APK_VERIFY=%s\n' "$APK_VERIFY"
printf 'INSTALL_RESULT=%s\n' "$INSTALL_RESULT"
printf 'INSTALL_EXIT=%s\n' "$INSTALL_EXIT"
printf 'APK_SHA256=%s\n' "$APK_SHA256"

printf '\n%s\n' '===== MUTATE: PROGRESS ====='

PROGRESS_TMP="$(mktemp "$SOURCE_ROOT/.Progress.md.XXXXXX")"
cat "$PROGRESS_FILE" > "$PROGRESS_TMP"

cat >> "$PROGRESS_TMP" <<PROGRESS_ENTRY

## 20261229-211401-BOSZM-BUILD-RUNNER-01 - Execution result continuation

- Continues: 20261229-211401-BOSZM-BUILD-RUNNER-01.
- User-provided Termux output confirms standard build runner completed successfully.
- Build result: PASS; runner exit: 0; Gradle exit: 0.
- APK verification: PASS; APK count: 1.
- APK: android/app/build/outputs/apk/debug/app-debug.apk.
- APK SHA256: 68e69b3ed0ee5fa749908ac8499f2163cdfc5a29c90f46c04c7b9dffae1bd20c.
- Install during that session: NOT_REQUESTED.
- This continuation closes the earlier GENERATED state using the execution output received from Bosz.
- Original CTRL-1 history remains unchanged.

## $SESSION_ID - Build and install APK for Home UI inspection

- Cloud baseline: 263440f476a5d043c0187a06cadbcb380f8f1406.
- Continues: 20261229-211401-BOSZM-BUILD-RUNNER-01.md.
- Scope: run standard build and request APK installation through BoszMbuild --install.
- Runner command: bash BoszM/tools/BoszMbuild --project android/ --install.
- Build result: $BUILD_RESULT.
- Gradle exit: $GRADLE_EXIT.
- APK count: $APK_COUNT.
- APK verification: $APK_VERIFY.
- APK SHA256: $APK_SHA256.
- Install result: $INSTALL_RESULT.
- Install exit: $INSTALL_EXIT.
- Runner exit: $RUNNER_EXIT.
- Runner output: $RUN_LOG.
- UI launch and visual inspection: NOT PERFORMED; awaiting manual device inspection.
- Source code changes: NONE.
- Dependencies changed: NONE.
- Backup: NOT_REQUIRED.
- Temporary output: $TMP_ROOT.
- CTRL-1 history: artifacts/command-history/$SESSION_ID.md.
- State: GENERATED until Bosz returns execution output.
- Updated: $(date -Iseconds).
PROGRESS_ENTRY

mv -f "$PROGRESS_TMP" "$PROGRESS_FILE"

printf 'PROGRESS_UPDATED=YES\n'

printf '\n%s\n' '===== MUTATE: CTRL-1 HISTORY ====='

HISTORY_TMP="$(mktemp "$HISTORY_DIR/.$SESSION_ID.XXXXXX")"

{
    cat <<HISTORY_HEADER
# CTRL-1 | $SESSION_ID

- Timestamp: $(date -Iseconds).
- Objective: build and install verified BoszM debug APK for Home UI inspection.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: 263440f476a5d043c0187a06cadbcb380f8f1406.
- Continues: 20261229-211401-BOSZM-BUILD-RUNNER-01.md.
- Approved scope: close previous build execution record and run build plus APK installation.
- Previous build session: 20261229-211401-BOSZM-BUILD-RUNNER-01.
- Previous build result: PASS, Gradle exit 0, APK verification PASS, APK count 1.
- Previous APK SHA256: 68e69b3ed0ee5fa749908ac8499f2163cdfc5a29c90f46c04c7b9dffae1bd20c.
- Runner: BoszM/tools/BoszMbuild.
- Exact invocation: bash BoszM/tools/BoszMbuild --project android/ --install.
- Build result: $BUILD_RESULT.
- Gradle exit: $GRADLE_EXIT.
- APK count: $APK_COUNT.
- APK verification: $APK_VERIFY.
- APK SHA256: $APK_SHA256.
- Install result: $INSTALL_RESULT.
- Install exit: $INSTALL_EXIT.
- Runner exit: $RUNNER_EXIT.
- Runner output: $RUN_LOG.
- UI launch and visual inspection: NOT PERFORMED; awaiting manual device inspection.
- Source files changed: NONE.
- Dependencies changed: NONE.
- Backup: NOT_REQUIRED.
- Temporary output: $TMP_ROOT.
- State: GENERATED until Bosz returns execution output.

## Exact executed payload

\`\`\`bash
HISTORY_HEADER
    printf '%s\n' "$CTRL1_PAYLOAD"
    cat <<'HISTORY_FOOTER'
\`\`\`
HISTORY_FOOTER
} > "$HISTORY_TMP"

mv -f "$HISTORY_TMP" "$HISTORY_FILE"

printf 'HISTORY_CREATED=%s\n' "$HISTORY_FILE"

printf '\n%s\n' '===== REPORT: RUNNER OUTPUT ====='
tail -n 55 "$RUN_LOG" || true

printf '\n%s\n' '===== REPORT: FILES TOUCHED ====='
printf '%s\n' "$PROGRESS_FILE" "$HISTORY_FILE"

printf '\n%s\n' '===== REPORT: BACKUP ====='
printf '%s\n' 'BACKUP=NOT_REQUIRED'

printf '\n%s\n' '===== REPORT: SHA256 ====='
sha256sum "$PROGRESS_FILE" "$HISTORY_FILE"

printf '\n%s\n' '===== REPORT: GIT STATUS ====='
git -C "$GIT_ROOT" status -s

printf '\n%s\n' '===== REPORT: DIFF STAT ====='
git -C "$GIT_ROOT" diff HEAD --stat

printf '\n%s\n' '===== FINAL RESULT ====='
printf 'SESSION_ID=%s\n' "$SESSION_ID"
printf 'BUILD_RESULT=%s\n' "$BUILD_RESULT"
printf 'INSTALL_RESULT=%s\n' "$INSTALL_RESULT"
printf 'RUNNER_EXIT=%s\n' "$RUNNER_EXIT"
printf 'PROGRESS=%s\n' "$PROGRESS_FILE"
printf 'HISTORY=%s\n' "$HISTORY_FILE"
printf 'RUN_LOG=%s\n' "$RUN_LOG"

exit "$RUNNER_EXIT"
\`\`\`
