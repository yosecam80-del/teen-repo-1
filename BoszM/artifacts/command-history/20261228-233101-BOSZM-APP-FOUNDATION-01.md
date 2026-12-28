# Command History: 20261228-233101-BOSZM-APP-FOUNDATION-01

- Session: `20261228-233101-BOSZM-APP-FOUNDATION-01`
- Generated: 2026-12-28T23:31:01+07:00
- Objective: Dựng App Foundation production theo kiến trúc đã duyệt.
- Approved scope: App Foundation, chưa triển khai Home hoặc storage feature.
- Cloud baseline: yosecam80-del/teen-repo-1, main, commit lấy từ local HEAD tại thời điểm chạy.
- Files planned: BoszM/android/**, BoszM/Progress.md.
- Backup: Không ghi đè production source; Progress được Git bảo toàn.
- Temp: `/data/data/com.termux/files/home/None/tmp/BoszM/20261228-233101-BOSZM-APP-FOUNDATION-01`.
- Status: GENERATED; chờ output thực thi và Cloud sync.
- Continues: Home Presentation implementation sau khi Foundation được kiểm tra.
- Exact executable payload follows.

```bash
#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

# ==================== SETUP ====================
GIT_ROOT="$(git -C "$HOME/teen-repo-1" rev-parse --show-toplevel)"
SOURCE_ROOT="$(realpath "$GIT_ROOT/BoszM")"
ANDROID_PROJECT="$SOURCE_ROOT/android"
PROGRESS="$SOURCE_ROOT/Progress.md"
SESSION="${SESSION:?}"
TMP_ROOT="${TMP_ROOT:?}"
HISTORY="${HISTORY:?}"
BASELINE="$(git -C "$GIT_ROOT" rev-parse HEAD)"

write_atomic() {
    local target="$1"
    local staged="$TMP_ROOT/$(basename "$target").new"
    mkdir -p "$(dirname "$target")"
    cat > "$staged"
    mv -f "$staged" "$target"
}

# ==================== MUTATE ====================
mkdir -p \
    "$ANDROID_PROJECT/app/src/main/java/com/boszm/app" \
    "$ANDROID_PROJECT/app/src/main" \
    "$ANDROID_PROJECT/core/domain/src/main/kotlin/com/boszm/core/domain" \
    "$ANDROID_PROJECT/core/application/src/main/kotlin/com/boszm/core/application" \
    "$ANDROID_PROJECT/core/designsystem/src/main/java/com/boszm/core/designsystem"

write_atomic "$ANDROID_PROJECT/settings.gradle.kts" <<'EOF'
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

rootProject.name = "BoszM"
include(":app")
include(":core:domain")
include(":core:application")
include(":core:designsystem")
EOF

write_atomic "$ANDROID_PROJECT/build.gradle.kts" <<'EOF'
plugins {
    id("com.android.application") version "9.6.0-rc01" apply false
    id("com.android.library") version "9.6.0-rc01" apply false
    id("org.jetbrains.kotlin.jvm") version "2.5.0" apply false
    id("org.jetbrains.kotlin.plugin.compose") version "2.5.0" apply false
}
EOF

write_atomic "$ANDROID_PROJECT/gradle.properties" <<'EOF'
android.useAndroidX=true
org.gradle.jvmargs=-Xmx2g -XX:MaxMetaspaceSize=768m -Dfile.encoding=UTF-8
org.gradle.parallel=false
kotlin.code.style=official
EOF

write_atomic "$ANDROID_PROJECT/core/domain/build.gradle.kts" <<'EOF'
plugins {
    id("org.jetbrains.kotlin.jvm")
}
EOF

write_atomic "$ANDROID_PROJECT/core/application/build.gradle.kts" <<'EOF'
plugins {
    id("org.jetbrains.kotlin.jvm")
}

dependencies {
    implementation(project(":core:domain"))
}
EOF

write_atomic "$ANDROID_PROJECT/core/designsystem/build.gradle.kts" <<'EOF'
plugins {
    id("com.android.library")
    id("org.jetbrains.kotlin.plugin.compose")
}

android {
    namespace = "com.boszm.core.designsystem"
    compileSdk {
        version = release(37) {
            minorApiLevel = 2
        }
    }

    defaultConfig {
        minSdk = 24
    }

    buildFeatures {
        compose = true
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}

kotlin {
    compilerOptions {
        jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17)
    }
}

dependencies {
    implementation(platform("androidx.compose:compose-bom:2026.12.00"))
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.material3:material3")
}
EOF

write_atomic "$ANDROID_PROJECT/app/build.gradle.kts" <<'EOF'
plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.plugin.compose")
}

android {
    namespace = "com.boszm"
    compileSdk {
        version = release(37) {
            minorApiLevel = 2
        }
    }

    defaultConfig {
        applicationId = "com.boszm"
        minSdk = 24
        targetSdk = 37
        versionCode = 1
        versionName = "0.1.0-foundation"
    }

    buildFeatures {
        compose = true
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}

kotlin {
    compilerOptions {
        jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17)
    }
}

dependencies {
    implementation(project(":core:application"))
    implementation(project(":core:designsystem"))

    implementation(platform("androidx.compose:compose-bom:2026.12.00"))
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.foundation:foundation")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.activity:activity-compose:1.13.1")
    implementation("androidx.navigation:navigation-compose:2.10.2")
}
EOF

write_atomic "$ANDROID_PROJECT/app/src/main/AndroidManifest.xml" <<'EOF'
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <application
        android:allowBackup="false"
        android:label="BoszM"
        android:supportsRtl="true"
        android:theme="@android:style/Theme.Material.NoActionBar">
        <activity
            android:name=".app.MainActivity"
            android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
EOF

write_atomic "$ANDROID_PROJECT/core/designsystem/src/main/java/com/boszm/core/designsystem/BoszMTheme.kt" <<'EOF'
package com.boszm.core.designsystem

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

private val BoszMDarkColors = darkColorScheme(
    primary = Color(0xFF8BE28B),
    onPrimary = Color(0xFF062006),
    secondary = Color(0xFFE0C36B),
    background = Color(0xFF050607),
    surface = Color(0xFF101316),
    onBackground = Color(0xFFF2F4F2),
    onSurface = Color(0xFFF2F4F2),
    error = Color(0xFFFF6B6B)
)

@Composable
fun BoszMTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = BoszMDarkColors,
        content = content
    )
}
EOF

write_atomic "$ANDROID_PROJECT/app/src/main/java/com/boszm/app/MainActivity.kt" <<'EOF'
package com.boszm.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.boszm.core.designsystem.BoszMTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        setContent {
            BoszMTheme {
                val navController = rememberNavController()

                NavHost(
                    navController = navController,
                    startDestination = "foundation"
                ) {
                    composable("foundation") {
                        Box(
                            modifier = Modifier.fillMaxSize(),
                            contentAlignment = Alignment.Center
                        ) {
                            Text(
                                text = "BOSZM",
                                style = MaterialTheme.typography.headlineMedium
                            )
                        }
                    }
                }
            }
        }
    }
}
EOF

PROGRESS_TMP="$TMP_ROOT/Progress.md.new"
cp -p "$PROGRESS" "$PROGRESS_TMP"

cat >> "$PROGRESS_TMP" <<EOF

## 8. App Foundation — đang triển khai

- Architecture approval: APPROVED.
- Production project: \`android/\`.
- Module boundaries: \`:app\`, \`:core:domain\`, \`:core:application\`, \`:core:designsystem\`.
- App là composition root và Presentation entry point.
- Domain và Application là Kotlin/JVM modules; Domain không phụ thuộc Android hoặc UI.
- DesignSystem chứa nền tảng giao diện Cosmic Black.
- Navigation Host mới có route nền \`foundation\`; chưa triển khai Home.
- LOCAL/TERMUX adapters, storage contracts và Home UI chưa thuộc lát cắt này.
- Build configuration tham chiếu smoke lab; minSdk 24 hiện chỉ là giá trị tạm, chưa khóa production.
- AGP 9.6.0-rc01 là release candidate; cần đánh giá lại trước khi khóa nền tảng ổn định.
- Implementation status: source đã được tạo trong phiên này; runtime build phải được ghi nhận riêng theo output.
- Session: \`$SESSION\`.
- Cloud baseline: \`$BASELINE\`.
EOF

mv -f "$PROGRESS_TMP" "$PROGRESS"

# Build bằng runner hiện có, không tự cài công cụ.
BUILD_RC=0
bash "$SOURCE_ROOT/tools/BoszMbuild" --project "$ANDROID_PROJECT" :app:assembleDebug || BUILD_RC=$?

# ==================== REPORT ====================
printf '\\n========== REPORT ==========\\n'
printf 'SESSION=%s\\n' "$SESSION"
printf 'BASELINE=%s\\n' "$BASELINE"
printf 'BUILD_EXIT=%s\\n' "$BUILD_RC"
printf 'ANDROID_PROJECT=%s\\n' "$ANDROID_PROJECT"
printf 'PROGRESS=%s\\n' "$PROGRESS"
printf 'HISTORY=%s\\n' "$HISTORY"

printf '\\n--- FILES TOUCHED ---\\n'
git -C "$GIT_ROOT" status --short

printf '\\n--- SHA256 ---\\n'
find "$ANDROID_PROJECT" -type f -not -path '*/.gradle/*' -print0 | sort -z | xargs -0 -r sha256sum
sha256sum "$PROGRESS" "$HISTORY"

printf '\\n--- GIT STATUS -s ---\\n'
git -C "$GIT_ROOT" status -s

printf '\\n--- GIT DIFF HEAD -- STAT ---\\n'
git -C "$GIT_ROOT" diff HEAD --stat

if [ "$BUILD_RC" -eq 0 ]; then
    printf '\\nFOUNDATION_BUILD=PASS\\n'
else
    printf '\\nFOUNDATION_BUILD=FAIL_OR_ENVIRONMENT_BLOCKED\\n'
fi
```
