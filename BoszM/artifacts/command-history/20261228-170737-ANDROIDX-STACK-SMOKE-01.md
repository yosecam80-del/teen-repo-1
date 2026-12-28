# Command History: ANDROIDX-STACK-SMOKE

- Session: `20261228-170737-androidx-stack-smoke`
- Generated at: `2026-12-28T17:08:14+07:00`
- Objective: Create a disposable Android project with the requested AndroidX stack and build it using the BoszM runner.
- Approved scope: Temporary source under `BoszM/.build-lab/`; no production implementation changes.
- Cloud baseline: `yosecam80-del/teen-repo-1`, branch `main`, API-confirmed baseline at session start.
- Touched files: temporary lab project, `BoszM/Progress.md`, this command-history record.
- Backup: `/data/data/com.termux/files/home/None/backup/BoszM/20261228-170737-androidx-stack-smoke/Progress.md.before`.
- Temp/log: `/data/data/com.termux/files/home/None/tmp/BoszM/20261228-170737-androidx-stack-smoke`.
- Gradle: `9.9.4`.
- Runner exit observed: `1`.
- Status: `FAIL`; runtime output confirmed Kotlin jvmTarget DSL compilation failure.

## Exact executable command text

```bash
#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

# ============================================================
# SETUP
# ============================================================
GIT_ROOT="$(git -C "$HOME/teen-repo-1/BoszM" rev-parse --show-toplevel)"
SOURCE_ROOT="$(realpath -e "$GIT_ROOT/BoszM")"
SESSION="${SESSION:?}"
TMP_ROOT="${TMP_ROOT:?}"
SCRIPT_PATH="${SCRIPT_PATH:?}"
BACKUP_ROOT="$HOME/None/backup/BoszM/$SESSION"

STAMP="$(date +%Y%m%d-%H%M%S)"
LAB_ROOT="$SOURCE_ROOT/.build-lab/androidx-stack-smoke-$SESSION"
PROGRESS="$SOURCE_ROOT/Progress.md"
HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"
HISTORY="$HISTORY_DIR/$STAMP-ANDROIDX-STACK-SMOKE-01.md"

GRADLE_BIN="$(command -v gradle)"
GRADLE_VERSION="$("$GRADLE_BIN" --version | awk '/^Gradle / {print $2; exit}')"

mkdir -p "$LAB_ROOT" "$HISTORY_DIR" "$BACKUP_ROOT"

printf '\n========== STATION SETUP ==========\n'
printf 'SESSION=%s\n' "$SESSION"
printf 'GIT_ROOT=%s\n' "$GIT_ROOT"
printf 'SOURCE_ROOT=%s\n' "$SOURCE_ROOT"
printf 'LAB_ROOT=%s\n' "$LAB_ROOT"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"
printf 'GRADLE_BIN=%s\n' "$GRADLE_BIN"
printf 'GRADLE_VERSION=%s\n' "$GRADLE_VERSION"
printf 'JAVA_VERSION='
java -version 2>&1 | head -n 1
printf 'ANDROID_SDK=%s\n' "${ANDROID_SDK_ROOT:-${ANDROID_HOME:-$HOME/android-sdk}}"

atomic_write() {
    local target="$1"
    local stage
    stage="$(mktemp "$TMP_ROOT/write.XXXXXX")"
    cat > "$stage"
    mv -f "$stage" "$target"
}

# ============================================================
# MUTATE
# ============================================================
printf '\n========== STATION MUTATE ==========\n'

mkdir -p \
    "$LAB_ROOT/app/src/main/java/com/boszm/stacksmoke"

atomic_write "$LAB_ROOT/settings.gradle.kts" <<'EOF'
pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "BoszM-AndroidX-Stack-Smoke"
include(":app")
EOF

atomic_write "$LAB_ROOT/build.gradle.kts" <<'EOF'
plugins {
    id("com.android.application") version "9.4.1" apply false
    id("org.jetbrains.kotlin.android") version "2.4.10" apply false
    id("org.jetbrains.kotlin.plugin.compose") version "2.4.10" apply false
}
EOF

atomic_write "$LAB_ROOT/gradle.properties" <<'EOF'
android.useAndroidX=true
android.builtInKotlin=false
android.newDsl=false
org.gradle.jvmargs=-Xmx2g -XX:MaxMetaspaceSize=768m -Dfile.encoding=UTF-8
org.gradle.parallel=false
kotlin.code.style=official
EOF

atomic_write "$LAB_ROOT/app/build.gradle.kts" <<'EOF'
plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
}

android {
    namespace = "com.boszm.stacksmoke"
    compileSdk = 37

    defaultConfig {
        applicationId = "com.boszm.stacksmoke"
        minSdk = 24
        targetSdk = 37
        versionCode = 1
        versionName = "1.0-smoke"
    }

    buildFeatures {
        compose = true
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }
}

dependencies {
    // Compose BOM controls Compose library versions.
    implementation(platform("androidx.compose:compose-bom:2026.12.00"))

    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.runtime:runtime")
    implementation("androidx.compose.foundation:foundation")
    implementation("androidx.compose.material:material")
    implementation("androidx.compose.material3:material3")

    // UI / AndroidX
    implementation("androidx.activity:activity-compose:1.13.1")
    implementation("androidx.core:core-ktx:1.20.0")
    implementation("androidx.appcompat:appcompat:1.8.0")

    // Architecture
    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.11.1")
    implementation("androidx.lifecycle:lifecycle-runtime-compose:2.11.1")
    implementation("androidx.lifecycle:lifecycle-viewmodel-compose:2.11.1")
    implementation("androidx.savedstate:savedstate-ktx:1.5.0")

    // Navigation
    implementation("androidx.navigation:navigation-compose:2.10.2")
    implementation("androidx.navigation3:navigation3-runtime:1.2.2")
    implementation("androidx.navigation3:navigation3-ui:1.2.2")

    // Database
    implementation("androidx.room3:room3-runtime:3.0.3")
    implementation("androidx.sqlite:sqlite:2.7.1")
    implementation("androidx.sqlite:sqlite-ktx:2.7.1")
    implementation("androidx.sqlite:sqlite-framework:2.7.1")

    // Storage
    implementation("androidx.datastore:datastore-preferences:1.3.0")

    // Async / Background
    implementation("androidx.work:work-runtime-ktx:2.12.0")
    implementation("androidx.paging:paging-runtime:3.5.3")
    implementation("androidx.paging:paging-compose:3.5.3")

    // Security
    implementation("androidx.security:security-crypto:1.1.0")

    // Media
    implementation("androidx.media3:media3-exoplayer:1.11.2")
    implementation("androidx.media3:media3-ui:1.11.2")

    // System
    implementation("androidx.documentfile:documentfile:1.1.0")
    implementation("androidx.webkit:webkit:1.18.0")
    implementation("androidx.fragment:fragment-ktx:1.9.2")
    implementation("androidx.window:window:1.5.1")
}
EOF

atomic_write "$LAB_ROOT/app/src/main/AndroidManifest.xml" <<'EOF'
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <application
        android:label="BoszM Stack Smoke"
        android:theme="@android:style/Theme.Material.Light.NoActionBar">
        <activity
            android:name=".MainActivity"
            android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
EOF

atomic_write "$LAB_ROOT/app/src/main/java/com/boszm/stacksmoke/MainActivity.kt" <<'EOF'
package com.boszm.stacksmoke

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        setContent {
            MaterialTheme {
                Surface(modifier = Modifier.fillMaxSize()) {
                    Column(modifier = Modifier.padding(24.dp)) {
                        Text(
                            text = "BoszM AndroidX Stack Smoke",
                            style = MaterialTheme.typography.headlineSmall
                        )
                        Text(text = "Compose BOM 2026.12.00")
                        Text(text = "Temporary build validation")
                    }
                }
            }
        }
    }
}
EOF

printf 'LAB_SOURCE_CREATED=%s\n' "$LAB_ROOT"

# Chạy đúng build runner của BoszM trên project tạm.
printf '\n--- BOSZM BUILD RUNNER ---\n'
set +e
bash "$SOURCE_ROOT/tools/boszm-build.sh" \
    --project "$LAB_ROOT" 2>&1 | tee "$TMP_ROOT/runner-output.log"
PIPE_STATUS=("${PIPESTATUS[@]}")
RUNNER_EXIT="${PIPE_STATUS[0]}"
set -e

printf 'RUNNER_EXIT=%s\n' "$RUNNER_EXIT"

# Lưu Progress trước khi bổ sung trạng thái lab.
cp -p "$PROGRESS" "$BACKUP_ROOT/Progress.md.before"

{
    cat "$PROGRESS"
    printf '\n## AndroidX Stack Smoke Lab\n\n'
    printf -- '- Session: `%s`\n' "$SESSION"
    printf -- '- Temporary source: `%s`\n' "${LAB_ROOT#"$SOURCE_ROOT"/}"
    printf -- '- Build runner: `tools/boszm-build.sh --project <lab-path>`\n'
    printf -- '- Gradle version observed: `%s`\n' "$GRADLE_VERSION"
    printf -- '- Runner exit observed: `%s`\n' "$RUNNER_EXIT"
    printf -- '- Command-history: `%s`\n' "${HISTORY#"$SOURCE_ROOT"/}"
    printf -- '- Status: GENERATED; await user output review before PASS/FAIL.\n'
    printf -- '- Production source: untouched.\n'
} > "$TMP_ROOT/Progress.md.new"

mv -f "$TMP_ROOT/Progress.md.new" "$PROGRESS"

# Ghi hồ sơ lệnh, giữ nguyên trạng thái GENERATED cho tới khi đối chiếu output.
{
    cat <<EOF
# Command History: ANDROIDX-STACK-SMOKE

- Session: \`$SESSION\`
- Generated at: \`$(date --iso-8601=seconds)\`
- Objective: Create a disposable Android project with the requested AndroidX stack and build it using the BoszM runner.
- Approved scope: Temporary source under \`BoszM/.build-lab/\`; no production implementation changes.
- Cloud baseline: \`yosecam80-del/teen-repo-1\`, branch \`main\`, API-confirmed baseline at session start.
- Touched files: temporary lab project, \`BoszM/Progress.md\`, this command-history record.
- Backup: \`$BACKUP_ROOT/Progress.md.before\`.
- Temp/log: \`$TMP_ROOT\`.
- Gradle: \`$GRADLE_VERSION\`.
- Runner exit observed: \`$RUNNER_EXIT\`.
- Status: \`GENERATED\`; await user-provided output review before PASS/FAIL.

## Exact executable command text

\`\`\`bash
EOF
    cat "$SCRIPT_PATH"
    printf '\n```\n'
} > "$TMP_ROOT/history.md.new"

mv -f "$TMP_ROOT/history.md.new" "$HISTORY"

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
printf 'PROGRESS_BACKUP=%s\n' "$BACKUP_ROOT/Progress.md.before"

printf '\n--- Generated source hashes ---\n'
find "$LAB_ROOT" -type f ! -path '*/build/*' -print0 |
    sort -z |
    xargs -0 -r sha256sum

printf '\n--- APK artifacts ---\n'
find "$LAB_ROOT" -type f -name '*.apk' -path '*/build/outputs/*' -print

printf '\n--- Git status ---\n'
git -C "$GIT_ROOT" status -s
printf '\n--- Git diff HEAD --stat ---\n'
git -C "$GIT_ROOT" diff HEAD --stat

printf '\n--- Final result ---\n'
if ((RUNNER_EXIT == 0)); then
    printf 'LAB_RUNNER_RESULT=EXIT_0_AWAITING_OUTPUT_REVIEW\n'
else
    printf 'LAB_RUNNER_RESULT=EXIT_%s_AWAITING_DIAGNOSIS\n' "$RUNNER_EXIT"
fi

exit "$RUNNER_EXIT"

```
