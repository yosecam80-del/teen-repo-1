#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
SOURCE_ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd -P)"
GIT_ROOT="$(git -C "$SOURCE_ROOT" rev-parse --show-toplevel)"
SESSION="$(date +%Y%m%d-%H%M%S)-boszm-build"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION"
mkdir -p "$TMP_ROOT"

PROJECT_DIR="$SOURCE_ROOT"
USE_WRAPPER=0
CHECK_ONLY=0
TASKS=()

usage() {
    cat <<'HELP'
BoszM Android Gradle Build Runner

Usage:
  bash BoszM/tools/boszm-build.sh --check
  bash BoszM/tools/boszm-build.sh
  bash BoszM/tools/boszm-build.sh bundleRelease
  bash BoszM/tools/boszm-build.sh --project PATH [TASK...]
  bash BoszM/tools/boszm-build.sh --use-wrapper [TASK...]

Options:
  --check          Inspect local build prerequisites without building.
  --project PATH   Select Android Gradle project directory.
  --use-wrapper    Use project's ./gradlew instead of Termux Gradle.
  --help           Show this help.

Default task: :app:assembleDebug
SDK default: ~/android-sdk
JDK default: $PREFIX/lib/jvm/java-21-openjdk
Logs: ~/None/tmp/BoszM/<session>/
HELP
}

while (($#)); do
    case "$1" in
        --help|-h)
            usage
            exit 0
            ;;
        --check)
            CHECK_ONLY=1
            shift
            ;;
        --project)
            PROJECT_DIR="${2:?Missing project path}"
            shift 2
            ;;
        --use-wrapper)
            USE_WRAPPER=1
            shift
            ;;
        --)
            shift
            TASKS+=("$@")
            break
            ;;
        -*)
            printf 'ERROR: Unknown option: %s\n' "$1" >&2
            usage >&2
            exit 2
            ;;
        *)
            TASKS+=("$1")
            shift
            ;;
    esac
done

if ((${#TASKS[@]} == 0)); then
    TASKS=(":app:assembleDebug")
fi

PROJECT_DIR="$(realpath -m "$PROJECT_DIR")"
SDK_ROOT="${ANDROID_SDK_ROOT:-${ANDROID_HOME:-$HOME/android-sdk}}"
SDK_ROOT="$(realpath -m "$SDK_ROOT")"
JAVA_HOME="${JAVA_HOME:-${PREFIX:-/data/data/com.termux/files/usr}/lib/jvm/java-21-openjdk}"
JAVA_HOME="$(realpath -m "$JAVA_HOME")"
GRADLE_BIN="${GRADLE_BIN:-$(command -v gradle || true)}"

printf '\n========== BOSZM BUILD ==========\n'
printf 'SESSION=%s\n' "$SESSION"
printf 'SOURCE_ROOT=%s\nPROJECT_DIR=%s\n' "$SOURCE_ROOT" "$PROJECT_DIR"
printf 'SDK_ROOT=%s\nJAVA_HOME=%s\n' "$SDK_ROOT" "$JAVA_HOME"
printf 'USE_WRAPPER=%s\nTASKS=' "$USE_WRAPPER"
printf '%q ' "${TASKS[@]}"
printf '\n'

command -v java >/dev/null
test -x "$JAVA_HOME/bin/java"
test -d "$SDK_ROOT/platforms"
test -d "$SDK_ROOT/build-tools"

BUILD_TOOLS="$(find "$SDK_ROOT/build-tools" -mindepth 1 -maxdepth 1 -type d -print | sort -V | tail -n 1)"
PLATFORM="$(find "$SDK_ROOT/platforms" -mindepth 1 -maxdepth 1 -type d -name 'android-*' -print | sort -V | tail -n 1)"

test -n "$BUILD_TOOLS"
test -n "$PLATFORM"
test -f "$PLATFORM/android.jar"

AAPT="$BUILD_TOOLS/aapt"
AAPT2="$BUILD_TOOLS/aapt2"
ZIPALIGN="$BUILD_TOOLS/zipalign"
APKSIGNER="$BUILD_TOOLS/apksigner"
JARSIGNER="$JAVA_HOME/bin/jarsigner"

for tool in "$AAPT" "$AAPT2" "$ZIPALIGN" "$APKSIGNER" "$JARSIGNER"; do
    test -x "$tool"
done

if ((USE_WRAPPER)); then
    GRADLE="$PROJECT_DIR/gradlew"
    test -f "$GRADLE"
else
    GRADLE="$GRADLE_BIN"
    test -n "$GRADLE"
    command -v "$GRADLE" >/dev/null
fi

export JAVA_HOME
export ANDROID_HOME="$SDK_ROOT"
export ANDROID_SDK_ROOT="$SDK_ROOT"
export PATH="$JAVA_HOME/bin:$SDK_ROOT/platform-tools:$PATH"

printf '\n--- Detected toolchain ---\n'
printf 'JAVA_VERSION='
java -version 2>&1 | head -n 1
printf 'GRADLE=%s\n' "$GRADLE"
printf 'BUILD_TOOLS=%s\n' "$BUILD_TOOLS"
printf 'PLATFORM=%s\n' "$PLATFORM"
printf 'ANDROID_JAR=%s\n' "$PLATFORM/android.jar"

if ((CHECK_ONLY)); then
    if [ -f "$PROJECT_DIR/settings.gradle" ] || [ -f "$PROJECT_DIR/settings.gradle.kts" ]; then
        printf 'PROJECT_GRADLE=FOUND\n'
    else
        printf 'PROJECT_GRADLE=NOT_INITIALIZED\n'
    fi
    printf 'CHECK_RESULT=PASS\n'
    exit 0
fi

if [ ! -f "$PROJECT_DIR/settings.gradle" ] && [ ! -f "$PROJECT_DIR/settings.gradle.kts" ]; then
    printf 'BUILD_STOP=Gradle settings file not found: %s\n' "$PROJECT_DIR" >&2
    printf 'BUILD_RESULT=NOT_READY\n' >&2
    exit 3
fi

if [ ! -x "$GRADLE" ] && [ "$GRADLE" != "$(command -v gradle || true)" ]; then
    printf 'BUILD_STOP=Gradle executable unavailable: %s\n' "$GRADLE" >&2
    exit 4
fi

BUILD_LOG="$TMP_ROOT/build.log"
printf '\n--- Gradle execution ---\n'
printf 'BUILD_LOG=%s\n' "$BUILD_LOG"

set +e
"$GRADLE" \
    --no-daemon \
    "-Pandroid.aapt2FromMavenOverride=$AAPT2" \
    -p "$PROJECT_DIR" \
    "${TASKS[@]}" 2>&1 | tee "$BUILD_LOG"
PIPE_STATUS=("${PIPESTATUS[@]}")
set -e

GRADLE_EXIT="${PIPE_STATUS[0]}"
if ((GRADLE_EXIT != 0)); then
    printf 'GRADLE_RESULT=FAIL\nGRADLE_EXIT=%s\n' "$GRADLE_EXIT" >&2
    exit "$GRADLE_EXIT"
fi

APK_COUNT=0
AAB_COUNT=0
while IFS= read -r -d '' artifact; do
    case "$artifact" in
        *.apk)
            APK_COUNT=$((APK_COUNT + 1))
            printf '\n--- APK verification: %s ---\n' "$artifact"
            "$ZIPALIGN" -c -v 4 "$artifact"
            "$APKSIGNER" verify --verbose --print-certs "$artifact"
            "$AAPT" dump badging "$artifact" >/dev/null
            sha256sum "$artifact"
            ;;
        *.aab)
            AAB_COUNT=$((AAB_COUNT + 1))
            printf '\n--- AAB verification: %s ---\n' "$artifact"
            unzip -tqq "$artifact"
            "$JARSIGNER" -verify -verbose -certs "$artifact"
            sha256sum "$artifact"
            ;;
    esac
done < <(find "$PROJECT_DIR" -type f \( -name '*.apk' -o -name '*.aab' \) -path '*/build/outputs/*' -print0)

if ((APK_COUNT + AAB_COUNT == 0)); then
    printf 'ARTIFACT_RESULT=NOT_FOUND\n' >&2
    exit 5
fi

printf '\nBUILD_RESULT=PASS\nAPK_COUNT=%s\nAAB_COUNT=%s\n' "$APK_COUNT" "$AAB_COUNT"
printf 'BUILD_LOG=%s\n' "$BUILD_LOG"
