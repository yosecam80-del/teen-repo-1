# Command History: ANDROID-BUILD-SURVEY-FIX-02

- Session: `20261228-154005-android-build-survey-fix-02`
- Generated at: `2026-12-28T15:40:05+07:00`
- Objective: Survey android-build toolkit scripts and build environment after correcting the previous heredoc failure.
- Approved scope: Read-only survey of android-build; create local survey report and command-history artifact.
- Cloud baseline: `yosecam80-del/teen-repo-1`, branch `main`, commit `2ffc2548b30ee8722c15c2fb6db6de7634e4ebe5`.
- Previous failed session: `20261228-153719-android-build-survey-fix`.
- Touched files: `BoszM/artifacts/command-history/20261228-154005-ANDROID-BUILD-SURVEY-FIX-02-01.md` only.
- Backup: None; no existing source or toolkit files are modified.
- Temp: `None/tmp/BoszM/20261228-154005-android-build-survey-fix-02/`.
- Survey report: `/data/data/com.termux/files/home/None/tmp/BoszM/20261228-154005-android-build-survey-fix-02/android-build-survey.md`.
- Status: `GENERATED`; runtime result is awaiting Bosz output.
- Cloud sync: LOCAL ONLY until independently confirmed through GitHub API.

## Exact executable runner payload

```bash
#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

SESSION="${1:?}"
GIT_ROOT="${2:?}"
SOURCE_ROOT="${3:?}"
ANDROID_BUILD_ROOT="${4:?}"
TMP_ROOT="${5:?}"
HISTORY_ROOT="${6:?}"
CLOUD_BASELINE="${7:?}"
PREVIOUS_FAILED_SESSION="${8:?}"

REPORT="$TMP_ROOT/android-build-survey.md"
REPORT_TMP="$REPORT.new"

printf '\n========== SETUP ==========\n'
printf 'SESSION=%s\n' "$SESSION"
printf 'GIT_ROOT=%s\n' "$GIT_ROOT"
printf 'SOURCE_ROOT=%s\n' "$SOURCE_ROOT"
printf 'ANDROID_BUILD_ROOT=%s\n' "$ANDROID_BUILD_ROOT"
printf 'CLOUD_BASELINE=%s\n' "$CLOUD_BASELINE"
printf 'PREVIOUS_FAILED_SESSION=%s\n' "$PREVIOUS_FAILED_SESSION"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"

mkdir -p "$TMP_ROOT" "$HISTORY_ROOT"

printf '\n========== MUTATE ==========\n'
printf 'SURVEY_MODE=READ_ONLY\n'
printf 'ANDROID_BUILD_MODIFICATION=NONE\n'
printf 'BOSZM_SOURCE_MODIFICATION=NONE\n'

{
    printf '# Android Build Toolkit Survey\n\n'
    printf -- '- Session: `%s`\n' "$SESSION"
    printf -- '- Cloud baseline: `%s`\n' "$CLOUD_BASELINE"
    printf -- '- Previous failed session: `%s`\n' "$PREVIOUS_FAILED_SESSION"
    printf -- '- Survey target: `%s`\n' "$ANDROID_BUILD_ROOT"
    printf -- '- Mode: READ ONLY\n\n'

    printf '## 1. Repository state\n\n'
    if [ -d "$ANDROID_BUILD_ROOT/.git" ]; then
        printf 'Branch: '
        git -C "$ANDROID_BUILD_ROOT" branch --show-current
        printf 'HEAD: '
        git -C "$ANDROID_BUILD_ROOT" rev-parse HEAD
        printf 'Latest commit:\n'
        git -C "$ANDROID_BUILD_ROOT" log -1 --format='%H%n%ci%n%s'
        printf 'Origin: '
        git -C "$ANDROID_BUILD_ROOT" remote get-url origin 2>/dev/null \
            | sed -E 's#(https?://)[^/@]+:[^/@]+@#\1[REDACTED]@#' || true
        printf '\nGit status:\n'
        git -C "$ANDROID_BUILD_ROOT" status --short
    else
        printf 'ANDROID_BUILD_GIT_REPOSITORY=NOT_FOUND\n'
    fi

    printf '\n## 2. File inventory\n\n'
    if [ -d "$ANDROID_BUILD_ROOT" ]; then
        find "$ANDROID_BUILD_ROOT" -maxdepth 5 -type f \
            \( -name '*.sh' -o -name '*.env' -o -name '*.toml' \
            -o -name '*.md' -o -name 'gradle.properties' \
            -o -name '*.properties' \) -print | sort
    else
        printf 'ANDROID_BUILD_DIRECTORY=NOT_FOUND\n'
    fi

    printf '\n## 3. Relevant source contents\n\n'
    if [ -d "$ANDROID_BUILD_ROOT" ]; then
        while IFS= read -r -d '' file; do
            printf '\n### FILE: %s\n\n' "${file#"$ANDROID_BUILD_ROOT"/}"
            sed -n '1,800p' "$file" \
                | sed -E 's/^([[:space:]]*[^#[:space:]]*(TOKEN|PASSWORD|SECRET|API[_-]?KEY|PRIVATE[_-]?KEY)[^=:#]*[=:][[:space:]]*).*/\1[REDACTED]/I'
            printf '\n'
        done < <(
            find "$ANDROID_BUILD_ROOT" -maxdepth 5 -type f \
                \( -path '*/bin/*.sh' \
                -o -path '*/lib/*.sh' \
                -o -path '*/profiles/*.env' \
                -o -path '*/templates/*.toml' \
                -o -iname 'README*' \
                -o -name 'gradle.properties' \
                -o -name '*.properties' \) \
                -print0 | sort -z
        )
    fi

    printf '\n## 4. Build environment\n\n'
    for var in JAVA_HOME ANDROID_HOME ANDROID_SDK_ROOT \
        ANDROID_NDK_HOME ANDROID_NDK_ROOT GRADLE_USER_HOME; do
        printf '%s=%s\n' "$var" "${!var-UNSET}"
    done

    printf '\nTool availability:\n'
    for tool in java javac gradle kotlinc sdkmanager adb aapt aapt2; do
        if command -v "$tool" >/dev/null 2>&1; then
            printf '%s=%s\n' "$tool" "$(command -v "$tool")"
        else
            printf '%s=NOT_FOUND\n' "$tool"
        fi
    done

    printf '\n## 5. SDK directory overview\n\n'
    for dir in "$HOME/android-sdk" "$HOME/android-sdk/platforms" \
        "$HOME/android-sdk/build-tools" "$HOME/android-sdk/ndk"; do
        if [ -d "$dir" ]; then
            printf '\n[%s]\n' "$dir"
            find "$dir" -mindepth 1 -maxdepth 2 -type d -print | sort
        else
            printf '%s=NOT_FOUND\n' "$dir"
        fi
    done
} > "$REPORT_TMP"

mv "$REPORT_TMP" "$REPORT"

STAMP="$(date +%Y%m%d-%H%M%S)"
NN=01
while :; do
    HISTORY_NAME="${STAMP}-ANDROID-BUILD-SURVEY-FIX-02-${NN}.md"
    HISTORY_FILE="$HISTORY_ROOT/$HISTORY_NAME"
    [ ! -e "$HISTORY_FILE" ] && break
    NN=$((NN + 1))
    printf -v NN '%02d' "$NN"
done

HISTORY_TMP="$TMP_ROOT/$HISTORY_NAME.new"

{
    printf '# Command History: ANDROID-BUILD-SURVEY-FIX-02\n\n'
    printf -- '- Session: `%s`\n' "$SESSION"
    printf -- '- Generated at: `%s`\n' "$(date '+%Y-%m-%dT%H:%M:%S%:z')"
    printf -- '- Objective: Survey android-build toolkit scripts and build environment after correcting the previous heredoc failure.\n'
    printf -- '- Approved scope: Read-only survey of android-build; create local survey report and command-history artifact.\n'
    printf -- '- Cloud baseline: `yosecam80-del/teen-repo-1`, branch `main`, commit `%s`.\n' "$CLOUD_BASELINE"
    printf -- '- Previous failed session: `%s`.\n' "$PREVIOUS_FAILED_SESSION"
    printf -- '- Touched files: `BoszM/artifacts/command-history/%s` only.\n' "$HISTORY_NAME"
    printf -- '- Backup: None; no existing source or toolkit files are modified.\n'
    printf -- '- Temp: `None/tmp/BoszM/%s/`.\n' "$SESSION"
    printf -- '- Survey report: `%s`.\n' "$REPORT"
    printf -- '- Status: `GENERATED`; runtime result is awaiting Bosz output.\n'
    printf -- '- Cloud sync: LOCAL ONLY until independently confirmed through GitHub API.\n\n'
    printf '## Exact executable runner payload\n\n```bash\n'
    cat "$0"
    printf '\n```\n\n'
    printf '## Runner invocation\n\n```bash\n'
    printf 'bash "$RUNNER" "$SESSION" "$GIT_ROOT" "$SOURCE_ROOT" "$ANDROID_BUILD_ROOT" "$TMP_ROOT" "$HISTORY_ROOT" "$CLOUD_BASELINE" "$PREVIOUS_FAILED_SESSION"\n'
    printf '```\n'
} > "$HISTORY_TMP"

mv "$HISTORY_TMP" "$HISTORY_FILE"

printf 'REPORT_CREATED=%s\n' "$REPORT"
printf 'HISTORY_CREATED=%s\n' "$HISTORY_FILE"
printf 'MUTATE_RESULT=COMPLETED\n'

printf '\n========== REPORT ==========\n'
cat "$REPORT"

printf '\n--- Hashes ---\n'
sha256sum "$REPORT" "$HISTORY_FILE" "$0"

printf '\n--- Backup ---\n'
printf 'BACKUP=NONE\n'

printf '\n--- Temp ---\n'
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"

printf '\n--- Git status ---\n'
git -C "$GIT_ROOT" status -s

printf '\n--- Git diff HEAD --stat ---\n'
git -C "$GIT_ROOT" diff HEAD --stat

printf '\nSURVEY_RESULT=COMPLETED\n'

```

## Runner invocation

```bash
bash "$RUNNER" "$SESSION" "$GIT_ROOT" "$SOURCE_ROOT" "$ANDROID_BUILD_ROOT" "$TMP_ROOT" "$HISTORY_ROOT" "$CLOUD_BASELINE" "$PREVIOUS_FAILED_SESSION"
```
