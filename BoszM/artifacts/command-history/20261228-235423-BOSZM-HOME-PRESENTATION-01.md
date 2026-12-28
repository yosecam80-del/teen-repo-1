# Command History: 20261228-235423-BOSZM-HOME-PRESENTATION-01

- Session: 20261228-235423-BOSZM-HOME-PRESENTATION-01
- Generated: 2026-12-28T23:54:23+07:00
- Objective: Triển khai Home Presentation theo phạm vi Bosz đã duyệt.
- Approved scope: Home điều hướng; bốn page đích và hai mục menu là placeholder riêng.
- Cloud baseline: yosecam80-del/teen-repo-1, branch main, commit 3b04bf59335273710e09b8245f00b4e520f259ed.
- Files planned: BoszM/android/app/src/main/java/com/boszm/app/HomeScreen.kt; MainActivity.kt; BoszM/Progress.md.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261228-235423-BOSZM-HOME-PRESENTATION-01.
- Temp: /data/data/com.termux/files/home/None/tmp/BoszM/20261228-235423-BOSZM-HOME-PRESENTATION-01.
- Status: GENERATED; chờ output thực thi và Cloud sync.
- Continues: Build và kiểm tra runtime Home Page.
- Exact executable payload follows.

```bash
#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

# ==================== SETUP ====================
GIT_ROOT="$(git -C "$HOME/teen-repo-1" rev-parse --show-toplevel)"
SOURCE_ROOT="$(realpath "$GIT_ROOT/BoszM")"
ANDROID_PROJECT="$SOURCE_ROOT/android"
APP_SRC="$ANDROID_PROJECT/app/src/main/java/com/boszm/app"
MAIN_ACTIVITY="$APP_SRC/MainActivity.kt"
HOME_SCREEN="$APP_SRC/HomeScreen.kt"
PROGRESS="$SOURCE_ROOT/Progress.md"

SESSION="${BOSZM_SESSION:?}"
TMP_ROOT="${BOSZM_TMP_ROOT:?}"
BACKUP_ROOT="${BOSZM_BACKUP_ROOT:?}"
HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"
HISTORY="$HISTORY_DIR/$SESSION.md"
BASELINE="$(git -C "$GIT_ROOT" rev-parse HEAD)"

mkdir -p "$TMP_ROOT" "$BACKUP_ROOT" "$HISTORY_DIR" "$APP_SRC"

if [ -f "$MAIN_ACTIVITY" ]; then
    mkdir -p "$BACKUP_ROOT/$(dirname "${MAIN_ACTIVITY#"$SOURCE_ROOT"/}")"
    cp -p "$MAIN_ACTIVITY" "$BACKUP_ROOT/${MAIN_ACTIVITY#"$SOURCE_ROOT"/}"
fi

if [ -f "$PROGRESS" ]; then
    cp -p "$PROGRESS" "$BACKUP_ROOT/Progress.md"
fi

write_atomic() {
    local target="$1"
    local staged="$TMP_ROOT/$(basename "$target").new"
    cat > "$staged"
    mv -f "$staged" "$target"
}

# ==================== MUTATE ====================
write_atomic "$HOME_SCREEN" <<'KOTLIN'
package com.boszm.app

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.weight
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val PortalBackground = Color(0xFF050607)
private val PortalSurface = Color(0xFF111619)
private val PortalBorder = Color(0xFF26332E)
private val PortalGreen = Color(0xFF8BE28B)
private val PortalGold = Color(0xFFE0C36B)
private val MutedText = Color(0xFF9AA6A0)

@Composable
fun HomeScreen(
    onNavigate: (String) -> Unit
) {
    var menuExpanded by remember { mutableStateOf(false) }

    Surface(
        modifier = Modifier.fillMaxSize(),
        color = PortalBackground
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(horizontal = 22.dp, vertical = 18.dp),
            verticalArrangement = Arrangement.spacedBy(22.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Column {
                    Text(
                        text = "BOSZM",
                        color = Color.White,
                        fontSize = 25.sp,
                        fontWeight = FontWeight.Bold,
                        letterSpacing = 3.sp
                    )
                    Text(
                        text = "COSMIC PORTAL",
                        color = MutedText,
                        fontSize = 9.sp,
                        letterSpacing = 2.5.sp
                    )
                }

                Spacer(modifier = Modifier.weight(1f))

                Column(horizontalAlignment = Alignment.End) {
                    Text(
                        text = "☰",
                        color = PortalGreen,
                        fontSize = 27.sp,
                        modifier = Modifier
                            .clickable { menuExpanded = true }
                            .padding(horizontal = 8.dp, vertical = 2.dp)
                    )

                    DropdownMenu(
                        expanded = menuExpanded,
                        onDismissRequest = { menuExpanded = false }
                    ) {
                        DropdownMenuItem(
                            text = { Text("Cài đặt") },
                            onClick = {
                                menuExpanded = false
                                onNavigate("settings")
                            }
                        )
                        DropdownMenuItem(
                            text = { Text("Hoạt động") },
                            onClick = {
                                menuExpanded = false
                                onNavigate("activity")
                            }
                        )
                    }
                }
            }

            Column(verticalArrangement = Arrangement.spacedBy(5.dp)) {
                Text(
                    text = "Không gian lưu trữ",
                    color = Color.White,
                    fontSize = 22.sp,
                    fontWeight = FontWeight.SemiBold
                )
                Text(
                    text = "Chọn khu vực để bắt đầu",
                    color = MutedText,
                    fontSize = 13.sp
                )
            }

            StorageGroup(
                title = "LOCAL",
                subtitle = "DỮ LIỆU TRÊN THIẾT BỊ",
                accent = PortalGreen,
                firstTitle = "Tệp LOCAL",
                firstDescription = "Duyệt và quản lý tệp trên thiết bị",
                firstRoute = "local_files",
                secondTitle = "Phương tiện LOCAL",
                secondDescription = "Hình ảnh, video và âm thanh",
                secondRoute = "local_media",
                onNavigate = onNavigate
            )

            StorageGroup(
                title = "TERMUX",
                subtitle = "MÔI TRƯỜNG TERMUX",
                accent = PortalGold,
                firstTitle = "Tệp TERMUX",
                firstDescription = "Truy cập dữ liệu thuộc Termux",
                firstRoute = "termux_files",
                secondTitle = "Phương tiện TERMUX",
                secondDescription = "Phương tiện trong vùng Termux",
                secondRoute = "termux_media",
                onNavigate = onNavigate
            )

            Spacer(modifier = Modifier.height(8.dp))

            Text(
                text = "BOSZM  •  PRIVATE STORAGE MANAGEMENT",
                color = Color(0xFF59645F),
                fontSize = 9.sp,
                letterSpacing = 1.2.sp,
                modifier = Modifier.align(Alignment.CenterHorizontally)
            )
        }
    }
}

@Composable
private fun StorageGroup(
    title: String,
    subtitle: String,
    accent: Color,
    firstTitle: String,
    firstDescription: String,
    firstRoute: String,
    secondTitle: String,
    secondDescription: String,
    secondRoute: String,
    onNavigate: (String) -> Unit
) {
    Column(verticalArrangement = Arrangement.spacedBy(11.dp)) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(9.dp)
        ) {
            Surface(
                color = accent,
                shape = RoundedCornerShape(2.dp),
                modifier = Modifier
                    .height(17.dp)
                    .padding(vertical = 1.dp)
            ) {
                Spacer(modifier = Modifier.padding(horizontal = 1.dp))
            }

            Column {
                Text(
                    text = title,
                    color = accent,
                    fontSize = 13.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 2.sp
                )
                Text(
                    text = subtitle,
                    color = MutedText,
                    fontSize = 9.sp,
                    letterSpacing = 1.sp
                )
            }
        }

        DestinationCard(
            title = firstTitle,
            description = firstDescription,
            accent = accent,
            marker = "01",
            onClick = { onNavigate(firstRoute) }
        )

        DestinationCard(
            title = secondTitle,
            description = secondDescription,
            accent = accent,
            marker = "02",
            onClick = { onNavigate(secondRoute) }
        )
    }
}

@Composable
private fun DestinationCard(
    title: String,
    description: String,
    accent: Color,
    marker: String,
    onClick: () -> Unit
) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick),
        shape = RoundedCornerShape(18.dp),
        colors = CardDefaults.cardColors(containerColor = PortalSurface),
        border = CardDefaults.outlinedCardBorder().copy(
            brush = androidx.compose.ui.graphics.SolidColor(PortalBorder)
        )
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 18.dp, vertical = 19.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = title,
                    color = Color.White,
                    fontSize = 17.sp,
                    fontWeight = FontWeight.SemiBold
                )
                Spacer(modifier = Modifier.height(5.dp))
                Text(
                    text = description,
                    color = MutedText,
                    fontSize = 11.sp
                )
            }

            Column(horizontalAlignment = Alignment.End) {
                Text(
                    text = marker,
                    color = accent,
                    fontSize = 10.sp,
                    letterSpacing = 1.sp
                )
                Text(
                    text = "↗",
                    color = accent,
                    fontSize = 23.sp
                )
            }
        }
    }
}

@Composable
fun DestinationPlaceholder(
    title: String,
    onBack: () -> Unit
) {
    Surface(
        modifier = Modifier.fillMaxSize(),
        color = PortalBackground
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(24.dp),
            verticalArrangement = Arrangement.spacedBy(18.dp)
        ) {
            Text(
                text = "‹  Quay lại",
                color = PortalGreen,
                modifier = Modifier.clickable(onClick = onBack)
            )
            Text(
                text = title,
                color = Color.White,
                fontSize = 24.sp,
                fontWeight = FontWeight.Bold
            )
            Card(
                colors = CardDefaults.cardColors(containerColor = PortalSurface),
                shape = RoundedCornerShape(16.dp)
            ) {
                Column(modifier = Modifier.padding(18.dp)) {
                    Text(
                        text = "Trang đang chờ triển khai",
                        color = Color.White,
                        fontWeight = FontWeight.SemiBold
                    )
                    Spacer(modifier = Modifier.height(7.dp))
                    Text(
                        text = "Chức năng của trang này chưa được triển khai. Chưa có dữ liệu hoặc quyền truy cập nào được giả định.",
                        color = MutedText,
                        fontSize = 13.sp
                    )
                }
            }
        }
    }
}
KOTLIN

write_atomic "$MAIN_ACTIVITY" <<'KOTLIN'
package com.boszm.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.runtime.Composable
import androidx.navigation.NavHostController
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
                BoszMNavigation(navController)
            }
        }
    }
}

@Composable
private fun BoszMNavigation(
    navController: NavHostController
) {
    NavHost(
        navController = navController,
        startDestination = "home"
    ) {
        composable("home") {
            HomeScreen(onNavigate = { route ->
                navController.navigate(route)
            })
        }

        composable("local_files") {
            DestinationPlaceholder("Tệp LOCAL") {
                navController.popBackStack()
            }
        }

        composable("local_media") {
            DestinationPlaceholder("Phương tiện LOCAL") {
                navController.popBackStack()
            }
        }

        composable("termux_files") {
            DestinationPlaceholder("Tệp TERMUX") {
                navController.popBackStack()
            }
        }

        composable("termux_media") {
            DestinationPlaceholder("Phương tiện TERMUX") {
                navController.popBackStack()
            }
        }

        composable("settings") {
            DestinationPlaceholder("Cài đặt") {
                navController.popBackStack()
            }
        }

        composable("activity") {
            DestinationPlaceholder("Hoạt động") {
                navController.popBackStack()
            }
        }
    }
}
KOTLIN

PROGRESS_TMP="$TMP_ROOT/Progress.md.new"
cp -p "$PROGRESS" "$PROGRESS_TMP"

cat >> "$PROGRESS_TMP" <<EOF

## 9. Home Presentation — triển khai theo phạm vi đã duyệt

- Approval: Bosz duyệt triển khai Home Presentation trong phiên hiện tại.
- Cloud baseline: $BASELINE.
- Home là trang điều hướng, không chứa nghiệp vụ storage hoặc filesystem.
- Home có thương hiệu BOSZM, menu phụ Cài đặt/Hoạt động và hai nhóm LOCAL/TERMUX.
- Bốn lối vào độc lập: Tệp LOCAL, Phương tiện LOCAL, Tệp TERMUX, Phương tiện TERMUX.
- Mỗi lối vào mở một route/page riêng.
- Các page đích hiện chỉ là placeholder; chưa có storage adapter, permission flow hoặc dữ liệu giả.
- LOCAL và TERMUX tiếp tục giữ ranh giới Storage Domain riêng.
- Source dự kiến: android/app/src/main/java/com/boszm/app/HomeScreen.kt và MainActivity.kt.
- Session: $SESSION.
- Implementation status: chờ build và kiểm tra runtime bằng output Bosz.
EOF

mv -f "$PROGRESS_TMP" "$PROGRESS"

# Lưu nguyên văn payload thực thi vào CTRL-1.
{
    cat <<EOF
# Command History: $SESSION

- Session: $SESSION
- Generated: $(date -Iseconds)
- Objective: Triển khai Home Presentation theo phạm vi Bosz đã duyệt.
- Approved scope: Home điều hướng; bốn page đích và hai mục menu là placeholder riêng.
- Cloud baseline: yosecam80-del/teen-repo-1, branch main, commit $BASELINE.
- Files planned: BoszM/android/app/src/main/java/com/boszm/app/HomeScreen.kt; MainActivity.kt; BoszM/Progress.md.
- Backup: $BACKUP_ROOT.
- Temp: $TMP_ROOT.
- Status: GENERATED; chờ output thực thi và Cloud sync.
- Continues: Build và kiểm tra runtime Home Page.
- Exact executable payload follows.

\`\`\`bash
EOF
    cat "$0"
    printf '\n%s\n' '```'
} > "$HISTORY"

# Build bằng runner hiện có, không cài thêm công cụ.
BUILD_RC=0
bash "$SOURCE_ROOT/tools/BoszMbuild" --project "$ANDROID_PROJECT" :app:assembleDebug || BUILD_RC=$?

# ==================== REPORT ====================
printf '\n========== REPORT ==========\n'
printf 'SESSION=%s\n' "$SESSION"
printf 'BASELINE=%s\n' "$BASELINE"
printf 'BUILD_EXIT=%s\n' "$BUILD_RC"
printf 'HOME_SCREEN=%s\n' "$HOME_SCREEN"
printf 'MAIN_ACTIVITY=%s\n' "$MAIN_ACTIVITY"
printf 'PROGRESS=%s\n' "$PROGRESS"
printf 'HISTORY=%s\n' "$HISTORY"
printf 'BACKUP_ROOT=%s\n' "$BACKUP_ROOT"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"

printf '\n--- TOUCHED FILES ---\n'
git -C "$GIT_ROOT" status --short

printf '\n--- SHA256 SOURCE FILES ---\n'
sha256sum "$HOME_SCREEN" "$MAIN_ACTIVITY" "$PROGRESS" "$HISTORY"

printf '\n--- GIT STATUS -s ---\n'
git -C "$GIT_ROOT" status -s

printf '\n--- GIT DIFF HEAD -- STAT ---\n'
git -C "$GIT_ROOT" diff HEAD --stat

if [ "$BUILD_RC" -eq 0 ]; then
    printf '\nHOME_BUILD=PASS\n'
else
    printf '\nHOME_BUILD=FAIL_OR_ENVIRONMENT_BLOCKED\n'
fi

```
