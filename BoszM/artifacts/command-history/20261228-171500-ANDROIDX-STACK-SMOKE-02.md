# Command History: ANDROIDX-STACK-SMOKE-02

- Session: `20261228-171500-androidx-stack-smoke-retry`
- Generated at: `2026-12-28T17:13:42+07:00`
- Objective: Repair Kotlin compiler DSL and retry AndroidX stack smoke build.
- Approved scope: Existing temporary lab only; production source untouched.
- Cloud baseline: `yosecam80-del/teen-repo-1`, branch `main`, commit `4dacaefad1be40a96dde21844ea20dfc16bd86e8`.
- Continues: `20261228-170737-ANDROIDX-STACK-SMOKE-01.md`.
- Touched files: lab root/app Gradle scripts, `BoszM/Progress.md`, this history record.
- Backup: `/data/data/com.termux/files/home/None/backup/BoszM/20261228-171500-androidx-stack-smoke-retry/Progress.md.before`
- Temp/log: `/data/data/com.termux/files/home/None/tmp/BoszM/20261228-171500-androidx-stack-smoke-retry`
- Runner exit: `1`
- Status: FAIL; runtime output confirmed compileSdk 37.0 is below the AndroidX 37.1 minimum.

## Exact executable command text

```bash
#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

GIT_ROOT="$(git -C "$HOME/teen-repo-1/BoszM" rev-parse --show-toplevel)"
SOURCE_ROOT="$(realpath -e "$GIT_ROOT/BoszM")"
SESSION="20261228-171500-androidx-stack-smoke-retry"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION"
LAB_ROOT="$SOURCE_ROOT/.build-lab/androidx-stack-smoke-20261228-170737-androidx-stack-smoke"

mkdir -p "$TMP_ROOT"

printf '\n========== BOSZM BUILD RUNNER ==========\n'
set +e
bash "$SOURCE_ROOT/tools/boszm-build.sh" --project "$LAB_ROOT" 2>&1 |
    tee "$TMP_ROOT/runner-output.log"
PIPE_STATUS=("${PIPESTATUS[@]}")
RUNNER_EXIT="${PIPE_STATUS[0]}"
set -e

printf 'RUNNER_EXIT=%s\n' "$RUNNER_EXIT"

printf '\n========== RUNTIME RESULT ==========\n'
printf 'BUILD_LAB=%s\n' "$LAB_ROOT"
printf 'BUILD_LOG=%s\n' "$TMP_ROOT/runner-output.log"
printf 'RUNNER_EXIT=%s\n' "$RUNNER_EXIT"

printf '\n--- APK artifacts ---\n'
find "$LAB_ROOT" -type f -name '*.apk' -path '*/build/outputs/*' -print

printf '\n--- Generated source hashes ---\n'
find "$LAB_ROOT" -type f \
    \( -name '*.gradle.kts' -o -name 'gradle.properties' -o -name '*.kt' -o -name '*.xml' \) \
    -print0 | sort -z | xargs -0 -r sha256sum

exit "$RUNNER_EXIT"

```
