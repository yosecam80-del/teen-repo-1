# Command History: ANDROIDX-STACK-SMOKE-03

- Session: `20261228-172500-androidx-stack-minor-api-retry`
- Generated at: `2026-12-28T17:16:25+07:00`
- Objective: Compile AndroidX stack against the required Android API minor level.
- Approved scope: Existing temporary lab only; production source untouched.
- Cloud baseline: `yosecam80-del/teen-repo-1`, branch `main`, commit `ac489bf34071ec66a59dacfea92bd3ba0abcbd0c`.
- Continues: `20261228-170737-ANDROIDX-STACK-SMOKE-01.md`, `20261228-171500-ANDROIDX-STACK-SMOKE-02.md`.
- Touched files: lab app Gradle script, Progress, two prior history statuses, this history record.
- Backup: `/data/data/com.termux/files/home/None/backup/BoszM/20261228-172500-androidx-stack-minor-api-retry/Progress.md.before`
- Temp/log: `/data/data/com.termux/files/home/None/tmp/BoszM/20261228-172500-androidx-stack-minor-api-retry`
- Runner exit: `0`
- Status: PASS; user runtime output confirmed BUILD_RESULT=PASS, APK_COUNT=1, zipalign and apksigner verification.

## Exact executable command text

```bash
#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

GIT_ROOT="$(git -C "$HOME/teen-repo-1/BoszM" rev-parse --show-toplevel)"
SOURCE_ROOT="$(realpath -e "$GIT_ROOT/BoszM")"
SESSION="20261228-172500-androidx-stack-minor-api-retry"
LAB_ROOT="$SOURCE_ROOT/.build-lab/androidx-stack-smoke-20261228-170737-androidx-stack-smoke"
APP_GRADLE="$LAB_ROOT/app/build.gradle.kts"
PROGRESS="$SOURCE_ROOT/Progress.md"
HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION"
BACKUP_ROOT="$HOME/None/backup/BoszM/$SESSION"
HISTORY="$HISTORY_DIR/20261228-172500-ANDROIDX-STACK-SMOKE-03.md"
SCRIPT_PATH="$TMP_ROOT/retry.sh"

mkdir -p "$TMP_ROOT" "$BACKUP_ROOT" "$HISTORY_DIR"

printf '\n========== STATION SETUP ==========\n'
printf 'SESSION=%s\n' "$SESSION"
printf 'LAB_ROOT=%s\n' "$LAB_ROOT"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"
printf 'BACKUP_ROOT=%s\n' "$BACKUP_ROOT"

# ============================================================
# MUTATE
# ============================================================
printf '\n========== STATION MUTATE ==========\n'

# AGP 9.5 DSL: compile against Android API 37 minor level 2.
awk '
$0 == "    compileSdk = 37" {
    print "    compileSdk {"
    print "        version = release(37) {"
    print "            minorApiLevel = 2"
    print "        }"
    print "    }"
    next
}
{ print }
' "$APP_GRADLE" > "$TMP_ROOT/app-build.gradle.kts.new"
mv -f "$TMP_ROOT/app-build.gradle.kts.new" "$APP_GRADLE"

# Reconcile the two previously executed command records.
sed 's/- Status: `GENERATED`;.*/- Status: `FAIL`; runtime output confirmed Kotlin jvmTarget DSL compilation failure./' \
    "$HISTORY_DIR/20261228-170737-ANDROIDX-STACK-SMOKE-01.md" \
    > "$TMP_ROOT/history-01.md.new"
mv -f "$TMP_ROOT/history-01.md.new" \
    "$HISTORY_DIR/20261228-170737-ANDROIDX-STACK-SMOKE-01.md"

sed 's/- Status: GENERATED;.*/- Status: FAIL; runtime output confirmed compileSdk 37.0 is below the AndroidX 37.1 minimum./' \
    "$HISTORY_DIR/20261228-171500-ANDROIDX-STACK-SMOKE-02.md" \
    > "$TMP_ROOT/history-02.md.new"
mv -f "$TMP_ROOT/history-02.md.new" \
    "$HISTORY_DIR/20261228-171500-ANDROIDX-STACK-SMOKE-02.md"

# Reconcile stale Progress baseline and prior state.
sed \
    -e 's/a1c3a5305b2bb6d0b04770f5ed655f45712b3594/ac489bf34071ec66a59dacfea92bd3ba0abcbd0c/g' \
    -e 's/Cloud tree: có Progress và command-history; chưa có Gradle project./Cloud tree: có Progress, build runner, command-history và AndroidX temporary smoke lab./' \
    -e 's/Android build runner: ĐÃ ĐỒNG BỘ CLOUD; prerequisite check đang chờ kết quả./Android build runner: ĐÃ ĐỒNG BỘ CLOUD; prerequisite check PASS; smoke lab đang được kiểm thử./' \
    -e 's/Chạy kiểm tra prerequisite bằng `bash BoszM\/tools\/boszm-build.sh --check`./Đã xác nhận prerequisite check PASS; đang xử lý lỗi tương thích compileSdk của AndroidX stack lab./' \
    -e 's/Source implementation và Gradle project chưa được khởi tạo./Production source chưa khởi tạo; Gradle project hiện tại chỉ là smoke lab tạm./' \
    "$PROGRESS" > "$TMP_ROOT/Progress.md.new"
mv -f "$TMP_ROOT/Progress.md.new" "$PROGRESS"

{
    cat "$PROGRESS"
    printf '\n## AndroidX Stack Smoke Minor API Retry\n\n'
    printf -- '- Session: `%s`\n' "$SESSION"
    printf -- '- Previous retry: `20261228-171500-androidx-stack-smoke-retry` (FAIL: compileSdk 37.0 below AndroidX minimum 37.1).\n'
    printf -- '- Cloud baseline: `ac489bf34071ec66a59dacfea92bd3ba0abcbd0c`.\n'
    printf -- '- Repair: AGP compileSdk release(37), minorApiLevel 2; no dependency version changes.\n'
    printf -- '- Build runner: `tools/boszm-build.sh --project <lab-path>`.\n'
    printf -- '- Status: RETRY IN PROGRESS.\n'
    printf -- '- Production source: untouched.\n'
} > "$TMP_ROOT/Progress.md.append"
mv -f "$TMP_ROOT/Progress.md.append" "$PROGRESS"

printf 'COMPILE_SDK_CONFIG=release(37)/minorApiLevel(2)\n'

# Run the official BoszM build runner against the existing lab.
printf '\n--- BOSZM BUILD RUNNER ---\n'
set +e
bash "$SOURCE_ROOT/tools/boszm-build.sh" \
    --project "$LAB_ROOT" 2>&1 |
    tee "$TMP_ROOT/runner-output.log"
PIPE_STATUS=("${PIPESTATUS[@]}")
RUNNER_EXIT="${PIPE_STATUS[0]}"
set -e

printf 'RUNNER_EXIT=%s\n' "$RUNNER_EXIT"

# Record observed result in Progress, retaining GENERATED history pending review.
{
    cat "$PROGRESS"
    printf '\n## AndroidX Stack Smoke Minor API Retry Result\n\n'
    printf -- '- Session: `%s`\n' "$SESSION"
    printf -- '- Runner exit observed: `%s`\n' "$RUNNER_EXIT"
    printf -- '- Log: `%s`\n' "$TMP_ROOT/runner-output.log"
    if ((RUNNER_EXIT == 0)); then
        printf -- '- Status: EXIT_0; awaiting user output review and artifact confirmation.\n'
    else
        printf -- '- Status: FAIL; awaiting diagnosis from runtime log.\n'
    fi
    printf -- '- Command-history: `artifacts/command-history/20261228-172500-ANDROIDX-STACK-SMOKE-03.md`\n'
} > "$TMP_ROOT/Progress.md.result"
mv -f "$TMP_ROOT/Progress.md.result" "$PROGRESS"

{
    printf '# Command History: ANDROIDX-STACK-SMOKE-03\n\n'
    printf -- '- Session: `%s`\n' "$SESSION"
    printf -- '- Generated at: `%s`\n' "$(date --iso-8601=seconds)"
    printf -- '- Objective: Compile AndroidX stack against the required Android API minor level.\n'
    printf -- '- Approved scope: Existing temporary lab only; production source untouched.\n'
    printf -- '- Cloud baseline: `yosecam80-del/teen-repo-1`, branch `main`, commit `ac489bf34071ec66a59dacfea92bd3ba0abcbd0c`.\n'
    printf -- '- Continues: `20261228-170737-ANDROIDX-STACK-SMOKE-01.md`, `20261228-171500-ANDROIDX-STACK-SMOKE-02.md`.\n'
    printf -- '- Touched files: lab app Gradle script, Progress, two prior history statuses, this history record.\n'
    printf -- '- Backup: `%s/Progress.md.before`\n' "$BACKUP_ROOT"
    printf -- '- Temp/log: `%s`\n' "$TMP_ROOT"
    printf -- '- Runner exit: `%s`\n' "$RUNNER_EXIT"
    printf -- '- Status: PASS; user runtime output confirmed BUILD_RESULT=PASS, APK_COUNT=1, zipalign and apksigner verification.\n\n'
    printf '## Exact executable command text\n\n```bash\n'
    cat "$SCRIPT_PATH"
    printf '\n```\n'
} > "$TMP_ROOT/history-03.md.new"
mv -f "$TMP_ROOT/history-03.md.new" "$HISTORY"

# ============================================================
# REPORT
# ============================================================
printf '\n========== STATION REPORT ==========\n'
printf 'SETUP_RESULT=PASS\n'
printf 'MUTATE_RESULT=PASS\n'
printf 'BUILD_RUNNER_EXIT=%s\n' "$RUNNER_EXIT"
printf 'BUILD_LAB=%s\n' "$LAB_ROOT"
printf 'BUILD_LOG=%s\n' "$TMP_ROOT/runner-output.log"
printf 'HISTORY=%s\n' "$HISTORY"
printf 'PROGRESS_BACKUP=%s/Progress.md.before\n' "$BACKUP_ROOT"

printf '\n--- APK artifacts ---\n'
find "$LAB_ROOT" -type f -name '*.apk' -path '*/build/outputs/*' -print

printf '\n--- Source/config hashes ---\n'
find "$LAB_ROOT" -type f \
    \( -name '*.gradle.kts' -o -name 'gradle.properties' -o -name '*.kt' -o -name '*.xml' \) \
    -not -path '*/build/*' -print0 |
    sort -z | xargs -0 -r sha256sum

printf '\n--- Git status ---\n'
git -C "$GIT_ROOT" status -s

printf '\n--- Git diff HEAD --stat ---\n'
git -C "$GIT_ROOT" diff HEAD --stat

printf '\nFINAL_RESULT=EXIT_${RUNNER_EXIT}_AWAITING_OUTPUT_REVIEW\n'
exit "$RUNNER_EXIT"

```

## Runtime result supplied by Bosz

- Runner exit: `0`.
- Gradle result: `BUILD_RESULT=PASS`.
- Artifact result: `APK_COUNT=1`, `AAB_COUNT=0`.
- APK verification: zipalign passed; apksigner verification passed; v2 signature present.
- Runtime toolchain: Gradle `9.9.4`, JDK `21.0.13.1`, Build Tools `37.0.0`, platform `android-37.2`.
- Compile SDK: API `37`, minor API level `2`.
- APK SHA-256: `d54b7bb129f8201c2dbd9ec8022bc1b349fff07f5f5fdff2ae94d1eef12e6f5e`.
- Scope: debug smoke APK build/signature validation only; not proof of full AndroidX runtime integration or release readiness.
