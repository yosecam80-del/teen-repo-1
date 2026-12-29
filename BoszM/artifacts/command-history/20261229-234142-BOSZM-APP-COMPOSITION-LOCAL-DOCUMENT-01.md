# CTRL-1 | 20261229-234142-BOSZM-APP-COMPOSITION-LOCAL-DOCUMENT-01

- Timestamp: 2026-12-29T23:42:18+07:00.
- Objective: connect LOCAL AndroidLocalDocumentAdapter and Application use cases at App composition root.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: fdd5e0f6545ebd964353a88904e3ed268aad394a.
- Continues: 20261229-231744-BOSZM-LOCAL-WRITE-LIFECYCLE-01.
- Approved scope: App composition root, MainActivity navigation injection, LocalFilesRoute dependency boundary, Progress, build and CTRL-1 history.
- Files touched:
  - android/app/src/main/java/com/boszm/app/BoszMAppContainer.kt
  - android/app/src/main/java/com/boszm/app/MainActivity.kt
  - android/app/src/main/java/com/boszm/app/LocalFilesRoute.kt
  - Progress.md
  - artifacts/command-history/20261229-234142-BOSZM-APP-COMPOSITION-LOCAL-DOCUMENT-01.md
- Dependencies: unchanged.
- Domain and Application source: unchanged.
- Adapter behavior: unchanged.
- Existing file listing and legacy preview flow: preserved.
- Build result: PASS.
- Build exit: 0.
- Build output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-234142-BOSZM-APP-COMPOSITION-LOCAL-DOCUMENT-01/build-runner-output.log.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261229-234142-BOSZM-APP-COMPOSITION-LOCAL-DOCUMENT-01.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-234142-BOSZM-APP-COMPOSITION-LOCAL-DOCUMENT-01.
- Runtime document operations: NOT VERIFIED.
- State: GENERATED until Bosz returns execution output.

## Exact executed payload

```bash
#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

# ============================================================
# SETUP
# ============================================================

GIT_ROOT="$(git -C "$HOME/teen-repo-1" rev-parse --show-toplevel)"
SOURCE_ROOT="$(realpath "$GIT_ROOT/BoszM")"
ANDROID_ROOT="$(realpath "$SOURCE_ROOT/android")"

SESSION_ID="$(date +%Y%m%d-%H%M%S)-BOSZM-APP-COMPOSITION-LOCAL-DOCUMENT-01"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION_ID"
BACKUP_ROOT="$HOME/None/backup/BoszM/$SESSION_ID"

APP_ROOT="$SOURCE_ROOT/android/app/src/main/java/com/boszm/app"
STORAGE_ROOT="$APP_ROOT/storage"

CONTAINER_FILE="$APP_ROOT/BoszMAppContainer.kt"
MAIN_FILE="$APP_ROOT/MainActivity.kt"
ROUTE_FILE="$APP_ROOT/LocalFilesRoute.kt"
PROGRESS_FILE="$SOURCE_ROOT/Progress.md"

HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"
HISTORY_FILE="$HISTORY_DIR/$SESSION_ID.md"
BUILD_LOG="$TMP_ROOT/build-runner-output.log"

mkdir -p "$TMP_ROOT" "$BACKUP_ROOT" "$HISTORY_DIR"

cp -p "$MAIN_FILE" "$BACKUP_ROOT/MainActivity.kt"
cp -p "$ROUTE_FILE" "$BACKUP_ROOT/LocalFilesRoute.kt"
cp -p "$PROGRESS_FILE" "$BACKUP_ROOT/Progress.md"

printf 'SESSION_ID=%s\n' "$SESSION_ID"
printf 'GIT_ROOT=%s\n' "$GIT_ROOT"
printf 'SOURCE_ROOT=%s\n' "$SOURCE_ROOT"
printf 'ANDROID_ROOT=%s\n' "$ANDROID_ROOT"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"
printf 'BACKUP_ROOT=%s\n' "$BACKUP_ROOT"

# ============================================================
# MUTATE
# ============================================================

CONTAINER_TMP="$(mktemp "$APP_ROOT/.BoszMAppContainer.kt.XXXXXX")"

cat > "$CONTAINER_TMP" <<'KOTLIN_CONTAINER'
package com.boszm.app

import android.content.Context
import com.boszm.app.storage.AndroidLocalDocumentAdapter
import com.boszm.core.application.storage.LocalDocumentUseCases

/**
 * App composition root.
 *
 * Infrastructure được khởi tạo tại App layer và được nối vào
 * Application thông qua Domain port.
 *
 * Không đưa Android API hoặc adapter implementation vào Core.
 */
class BoszMAppContainer(context: Context) {

    private val localDocumentPort =
        AndroidLocalDocumentAdapter(context.applicationContext)

    val localDocumentUseCases =
        LocalDocumentUseCases(localDocumentPort)
}
KOTLIN_CONTAINER

mv -f "$CONTAINER_TMP" "$CONTAINER_FILE"
CONTAINER_TMP=""

printf 'APP_CONTAINER=WRITTEN\n'

MAIN_TMP="$(mktemp "$APP_ROOT/.MainActivity.kt.XXXXXX")"

cat > "$MAIN_TMP" <<'KOTLIN_MAIN'
package com.boszm.app

import android.os.Bundle
import android.net.Uri
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.navigation.NavHostController
import androidx.navigation.NavType
import androidx.navigation.navArgument
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.boszm.core.designsystem.BoszMTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        setContent {
            BoszMTheme {
                val appContainer = remember {
                    BoszMAppContainer(applicationContext)
                }

                val navController = rememberNavController()

                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = MaterialTheme.colorScheme.background
                ) {
                    Box(
                        modifier = Modifier
                            .fillMaxSize()
                            .safeDrawingPadding()
                    ) {
                        BoszMNavigation(
                            navController = navController,
                            appContainer = appContainer
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun BoszMNavigation(
    navController: NavHostController,
    appContainer: BoszMAppContainer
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
            LocalFilesRoute(
                onBack = { navController.popBackStack() },
                onOpenFile = { entry ->
                    navController.navigate(
                        "local_file_preview?reference=${Uri.encode(entry.reference)}&name=${Uri.encode(entry.displayName)}"
                    )
                },
                onHome = {
                    navController.navigate("home") {
                        popUpTo("home") { inclusive = false }
                        launchSingleTop = true
                    }
                },
                localDocumentUseCases = appContainer.localDocumentUseCases
            )
        }

        composable(
            route = "local_file_preview?reference={reference}&name={name}",
            arguments = listOf(
                navArgument("reference") { type = NavType.StringType },
                navArgument("name") { type = NavType.StringType }
            )
        ) { backStackEntry ->
            LocalTextPreviewRoute(
                reference = backStackEntry.arguments?.getString("reference").orEmpty(),
                displayName = backStackEntry.arguments?.getString("name").orEmpty(),
                onBack = { navController.popBackStack() },
                onHome = {
                    navController.navigate("home") {
                        popUpTo("home") { inclusive = false }
                        launchSingleTop = true
                    }
                }
            )
        }

        composable("local_media") {
            DestinationPlaceholder(
                "Phương tiện LOCAL",
                onBack = { navController.popBackStack() },
                onHome = {
                    navController.navigate("home") {
                        popUpTo("home") { inclusive = false }
                        launchSingleTop = true
                    }
                }
            )
        }

        composable("termux_files") {
            DestinationPlaceholder(
                "Tệp TERMUX",
                onBack = { navController.popBackStack() },
                onHome = {
                    navController.navigate("home") {
                        popUpTo("home") { inclusive = false }
                        launchSingleTop = true
                    }
                }
            )
        }

        composable("termux_media") {
            DestinationPlaceholder(
                "Phương tiện TERMUX",
                onBack = { navController.popBackStack() },
                onHome = {
                    navController.navigate("home") {
                        popUpTo("home") { inclusive = false }
                        launchSingleTop = true
                    }
                }
            )
        }

        composable("settings") {
            DestinationPlaceholder(
                "Cài đặt",
                onBack = { navController.popBackStack() },
                onHome = {
                    navController.navigate("home") {
                        popUpTo("home") { inclusive = false }
                        launchSingleTop = true
                    }
                }
            )
        }

        composable("activity") {
            DestinationPlaceholder(
                "Hoạt động",
                onBack = { navController.popBackStack() },
                onHome = {
                    navController.navigate("home") {
                        popUpTo("home") { inclusive = false }
                        launchSingleTop = true
                    }
                }
            )
        }
    }
}
KOTLIN_MAIN

mv -f "$MAIN_TMP" "$MAIN_FILE"
MAIN_TMP=""

printf 'MAIN_ACTIVITY=WRITTEN\n'

ROUTE_TMP="$(mktemp "$APP_ROOT/.LocalFilesRoute.kt.XXXXXX")"

cat > "$ROUTE_TMP" <<'KOTLIN_ROUTE'
package com.boszm.app

import android.app.Activity
import android.content.ActivityNotFoundException
import android.content.ClipboardManager
import android.content.Context
import android.content.ClipData
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.provider.Settings
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.boszm.app.storage.AndroidLocalStorageAdapter
import com.boszm.core.application.storage.ConnectLocalStorage
import com.boszm.core.application.storage.GetLocalStorageRoot
import com.boszm.core.application.storage.ListLocalStorageChildren
import com.boszm.core.application.storage.LocalDocumentUseCases
import com.boszm.core.domain.storage.LocalStorageEntry
import com.boszm.core.domain.storage.LocalStorageFailure
import com.boszm.core.domain.storage.LocalStorageResult
import kotlinx.coroutines.launch

private val LocalBackground = Color(0xFF050607)
private val LocalSurface = Color(0xFF111619)
private val LocalBorder = Color(0xFF26332E)
private val LocalGreen = Color(0xFF8BE28B)
private val LocalGold = Color(0xFFE0C36B)
private val LocalMuted = Color(0xFF9AA6A0)

/**
 * LocalDocumentUseCases được cung cấp từ App composition root.
 * Lát Reader/Editor tiếp theo sẽ tiêu thụ dependency này.
 *
 * Danh sách và điều hướng file hiện tại vẫn giữ LocalStoragePort.
 */
@Suppress("UNUSED_PARAMETER")
@Composable
fun LocalFilesRoute(
    onBack: () -> Unit,
    onHome: () -> Unit,
    onOpenFile: (LocalStorageEntry) -> Unit,
    localDocumentUseCases: LocalDocumentUseCases
) {
    val context = LocalContext.current
    val adapter = remember(context) { AndroidLocalStorageAdapter(context) }
    val getRoot = remember(adapter) { GetLocalStorageRoot(adapter) }
    val connect = remember(adapter) { ConnectLocalStorage(adapter) }
    val listChildren = remember(adapter) { ListLocalStorageChildren(adapter) }
    val scope = rememberCoroutineScope()

    var stack by remember { mutableStateOf<List<LocalStorageEntry>>(emptyList()) }
    var entries by remember { mutableStateOf<List<LocalStorageEntry>>(emptyList()) }
    var loading by remember { mutableStateOf(true) }
    var failure by remember { mutableStateOf<LocalStorageFailure?>(null) }
    var fullAccessGranted by remember { mutableStateOf(adapter.hasAllFilesAccess()) }
    var menuExpanded by remember { mutableStateOf(false) }

    suspend fun loadChildren(parent: LocalStorageEntry) {
        loading = true
        failure = null
        when (val result = listChildren(parent.reference)) {
            is LocalStorageResult.Success -> entries = result.value
            is LocalStorageResult.Failure -> {
                failure = result.reason
                entries = emptyList()
                if (result.reason == LocalStorageFailure.PERMISSION_REVOKED) {
                    stack = emptyList()
                }
            }
        }
        loading = false
    }

    suspend fun loadRoot() {
        fullAccessGranted = adapter.hasAllFilesAccess()
        loading = true
        failure = null
        when (val result = getRoot()) {
            is LocalStorageResult.Success -> {
                val root = result.value
                if (root == null) {
                    stack = emptyList()
                    entries = emptyList()
                    loading = false
                } else {
                    stack = listOf(root)
                    loadChildren(root)
                }
            }
            is LocalStorageResult.Failure -> {
                stack = emptyList()
                entries = emptyList()
                failure = result.reason
                loading = false
            }
        }
    }

    val picker = rememberLauncherForActivityResult(
        ActivityResultContracts.StartActivityForResult()
    ) { result ->
        val data = result.data
        val uri = data?.data
        if (result.resultCode == Activity.RESULT_OK && uri != null) {
            val flags = data.flags
            scope.launch {
                loading = true
                failure = null
                when (
                    val connected = connect(
                        uri.toString(),
                        flags and Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION != 0,
                        flags and Intent.FLAG_GRANT_READ_URI_PERMISSION != 0,
                        flags and Intent.FLAG_GRANT_WRITE_URI_PERMISSION != 0
                    )
                ) {
                    is LocalStorageResult.Success -> {
                        stack = listOf(connected.value)
                        loadChildren(connected.value)
                    }
                    is LocalStorageResult.Failure -> {
                        failure = connected.reason
                        loading = false
                    }
                }
            }
        }
    }

    val fullAccessSettings = rememberLauncherForActivityResult(
        ActivityResultContracts.StartActivityForResult()
    ) {
        scope.launch {
            fullAccessGranted = adapter.hasAllFilesAccess()
            loadRoot()
        }
    }

    fun requestFullAccess() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            val intent = Intent(
                Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION
            ).apply {
                data = Uri.parse("package:${context.packageName}")
            }

            try {
                fullAccessSettings.launch(intent)
            } catch (_: ActivityNotFoundException) {
                fullAccessSettings.launch(
                    Intent(Settings.ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION)
                )
            }
        }
    }

    fun chooseLocation() {
        val intent = Intent(Intent.ACTION_OPEN_DOCUMENT_TREE).apply {
            addFlags(
                Intent.FLAG_GRANT_READ_URI_PERMISSION or
                    Intent.FLAG_GRANT_WRITE_URI_PERMISSION or
                    Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION or
                    Intent.FLAG_GRANT_PREFIX_URI_PERMISSION
            )
        }
        picker.launch(intent)
    }

    fun goBack() {
        if (stack.size > 1) {
            val nextStack = stack.dropLast(1)
            stack = nextStack
            scope.launch { loadChildren(nextStack.last()) }
        } else {
            onBack()
        }
    }

    BackHandler(enabled = stack.size > 1) {
        goBack()
    }

    LaunchedEffect(Unit) {
        fullAccessGranted = adapter.hasAllFilesAccess()
        loadRoot()
    }

    Surface(
        modifier = Modifier.fillMaxSize(),
        color = LocalBackground
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(horizontal = 20.dp, vertical = 18.dp),
            verticalArrangement = Arrangement.spacedBy(18.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "BOSZM",
                    color = Color.White,
                    fontSize = 21.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 2.5.sp,
                    modifier = Modifier.clickable(onClick = onHome)
                )
                Spacer(modifier = Modifier.weight(1f))
                Text(
                    text = "TỆP LOCAL",
                    color = Color.White,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 1.5.sp
                )
                Spacer(modifier = Modifier.weight(1f))
                Box {
                    Text(
                        text = "⋮",
                        color = LocalGreen,
                        fontSize = 25.sp,
                        modifier = Modifier.clickable { menuExpanded = true }
                    )
                    DropdownMenu(
                        expanded = menuExpanded,
                        onDismissRequest = { menuExpanded = false }
                    ) {
                    DropdownMenuItem(
                        text = { Text("Làm mới") },
                        onClick = {
                            menuExpanded = false
                            scope.launch {
                                stack.lastOrNull()?.let { loadChildren(it) } ?: loadRoot()
                            }
                        }
                    )
                    DropdownMenuItem(
                        text = {
                            Text(
                                when {
                                    Build.VERSION.SDK_INT < Build.VERSION_CODES.R ->
                                        "Quyền: SAF"
                                    fullAccessGranted -> "Quyền: Toàn bộ tệp đã bật"
                                    else -> "Quyền: Chưa bật toàn bộ tệp"
                                }
                            )
                        },
                        enabled = false,
                        onClick = {}
                    )
                    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
                        DropdownMenuItem(
                            text = {
                                Text(
                                    if (fullAccessGranted) "Quản lý quyền toàn bộ tệp"
                                    else "Cấp quyền toàn bộ tệp"
                                )
                            },
                            onClick = {
                                menuExpanded = false
                                requestFullAccess()
                            }
                        )
                    }
                    DropdownMenuItem(
                        text = {
                            Text(
                                if (stack.isEmpty()) "Chọn thư mục SAF"
                                else "Đổi thư mục SAF"
                            )
                        },
                        onClick = {
                            menuExpanded = false
                            chooseLocation()
                        }
                    )
                    }
                }
            }

            if (stack.isNotEmpty()) {
                Column(verticalArrangement = Arrangement.spacedBy(7.dp)) {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text(
                            "VỊ TRÍ",
                            color = LocalMuted,
                            fontSize = 10.sp,
                            letterSpacing = 1.2.sp
                        )
                        Spacer(modifier = Modifier.weight(1f))
                        Text(
                            "▢",
                            color = LocalGreen,
                            fontSize = 20.sp,
                            modifier = Modifier.clickable {
                                val current = stack.lastOrNull() ?: return@clickable
                                val parsed = Uri.parse(current.reference)
                                val address = if (parsed.scheme == "file") {
                                    parsed.path ?: current.reference
                                } else {
                                    current.reference
                                }
                                val clipboard = context.getSystemService(
                                    Context.CLIPBOARD_SERVICE
                                ) as ClipboardManager
                                clipboard.setPrimaryClip(
                                    ClipData.newPlainText("Địa chỉ lưu trữ", address)
                                )
                            }
                        )
                    }
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        stack.forEachIndexed { index, item ->
                            if (index > 0) {
                                Text(
                                    " / ",
                                    color = LocalMuted,
                                    fontSize = 13.sp
                                )
                            }
                            Text(
                                item.displayName,
                                color = if (index == stack.lastIndex) Color.White else LocalGreen,
                                fontSize = 13.sp,
                                fontWeight = if (index == stack.lastIndex) {
                                    FontWeight.SemiBold
                                } else {
                                    FontWeight.Normal
                                }
                            )
                        }
                    }
                }
            }

            when {
                loading -> Text("Đang tải danh sách…", color = LocalMuted)
                failure != null -> {
                    Card(
                        colors = CardDefaults.cardColors(containerColor = LocalSurface),
                        shape = RoundedCornerShape(16.dp)
                    ) {
                        Column(
                            modifier = Modifier.padding(18.dp),
                            verticalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            Text(
                                failureMessage(failure!!),
                                color = Color.White,
                                fontWeight = FontWeight.SemiBold
                            )
                            Text(
                                "Kiểm tra quyền truy cập hoặc chọn lại vị trí lưu trữ.",
                                color = LocalMuted,
                                fontSize = 12.sp
                            )
                        }
                    }
                }
                stack.isNotEmpty() -> {
                    if (entries.isEmpty()) {
                        Text(
                            "Thư mục này chưa có nội dung.",
                            color = LocalMuted
                        )
                    } else {
                        val sorted = entries.sortedWith(
                            compareByDescending<LocalStorageEntry> { it.isDirectory }
                                .thenBy { it.displayName.lowercase() }
                        )
                        sorted.forEach { entry ->
                            Row(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .clickable(
                                        enabled = entry.isDirectory ||
                                            entry.capabilities.contains(
                                                com.boszm.core.domain.storage.LocalStorageCapability.READ
                                            )
                                    ) {
                                        if (entry.isDirectory) {
                                            stack = stack + entry
                                            scope.launch { loadChildren(entry) }
                                        } else {
                                            onOpenFile(entry)
                                        }
                                    }
                                    .padding(vertical = 12.dp, horizontal = 8.dp),
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                Text(
                                    if (entry.isDirectory) "▰" else "▤",
                                    color = if (entry.isDirectory) LocalGold else LocalGreen,
                                    fontSize = 22.sp
                                )
                                Column(
                                    modifier = Modifier
                                        .weight(1f)
                                        .padding(start = 13.dp),
                                    verticalArrangement = Arrangement.spacedBy(3.dp)
                                ) {
                                    Text(
                                        entry.displayName,
                                        color = Color.White,
                                        fontSize = 14.sp,
                                        fontWeight = FontWeight.Medium
                                    )
                                    Text(
                                        entryMetadata(entry),
                                        color = LocalMuted,
                                        fontSize = 10.sp
                                    )
                                }
                                if (entry.isDirectory) {
                                    Text("›", color = LocalGreen, fontSize = 22.sp)
                                }
                            }
                            Surface(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(start = 42.dp),
                                color = LocalBorder
                            ) {
                                Spacer(modifier = Modifier.padding(top = 0.5.dp))
                            }
                        }
                    }
                }
                else -> {
                    Card(
                        colors = CardDefaults.cardColors(containerColor = LocalSurface),
                        shape = RoundedCornerShape(16.dp)
                    ) {
                        Column(
                            modifier = Modifier.padding(18.dp),
                            verticalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            Text(
                                if (failure == null) "Chưa có vị trí để duyệt"
                                else failureMessage(failure!!),
                                color = Color.White,
                                fontWeight = FontWeight.SemiBold
                            )
                            Text(
                                "Chọn vị trí lưu trữ để bắt đầu. Quyền truy cập sẽ được lưu nếu provider hỗ trợ.",
                                color = LocalMuted,
                                fontSize = 12.sp
                            )
                        }
                    }
                }
            }
        }
    }
}

private fun failureMessage(reason: LocalStorageFailure): String =
    when (reason) {
        LocalStorageFailure.ACCESS_DENIED ->
            "Nguồn lưu trữ từ chối quyền truy cập."
        LocalStorageFailure.PERMISSION_REVOKED ->
            "Quyền truy cập đã mất hoặc bị thu hồi."
        LocalStorageFailure.NOT_FOUND ->
            "Vị trí không còn tồn tại."
        LocalStorageFailure.UNSUPPORTED ->
            "Nguồn lưu trữ không hỗ trợ thao tác này."
        LocalStorageFailure.PROVIDER_UNAVAILABLE ->
            "Nguồn lưu trữ hiện không khả dụng."
        LocalStorageFailure.INVALID_REFERENCE ->
            "Địa chỉ tài nguyên không hợp lệ."
        LocalStorageFailure.IO_ERROR ->
            "Đã xảy ra lỗi khi truy cập dữ liệu."
    }

private fun entryMetadata(entry: LocalStorageEntry): String {
    if (entry.isDirectory) return "Thư mục"
    val size = entry.sizeBytes?.let {
        when {
            it < 1024 -> "$it B"
            it < 1024 * 1024 -> "${it / 1024} KB"
            else -> String.format("%.1f MB", it / (1024.0 * 1024.0))
        }
    }
    return listOfNotNull(entry.mimeType, size).joinToString(" · ")
}
KOTLIN_ROUTE

mv -f "$ROUTE_TMP" "$ROUTE_FILE"
ROUTE_TMP=""

printf 'LOCAL_FILES_ROUTE=WRITTEN\n'

BUILD_RESULT="FAIL"
BUILD_EXIT=125

if bash "$SOURCE_ROOT/tools/BoszMbuild" --project "$ANDROID_ROOT" > "$BUILD_LOG" 2>&1; then
    BUILD_RESULT="PASS"
    BUILD_EXIT=0
else
    BUILD_EXIT=$?
fi

printf 'BUILD_RESULT=%s\n' "$BUILD_RESULT"
printf 'BUILD_EXIT=%s\n' "$BUILD_EXIT"
printf 'BUILD_LOG=%s\n' "$BUILD_LOG"

PROGRESS_TMP="$(mktemp "$SOURCE_ROOT/.Progress.md.XXXXXX")"
cat "$PROGRESS_FILE" > "$PROGRESS_TMP"

cat >> "$PROGRESS_TMP" <<PROGRESS_ENTRY

## $SESSION_ID - App composition for LOCAL document use cases

- Cloud baseline: fdd5e0f6545ebd964353a88904e3ed268aad394a.
- Continues: 20261229-231744-BOSZM-LOCAL-WRITE-LIFECYCLE-01.
- Approved scope: connect LOCAL Android document adapter and Application use cases at App composition root.
- Added: android/app/src/main/java/com/boszm/app/BoszMAppContainer.kt.
- Composition: AndroidLocalDocumentAdapter is constructed with applicationContext; LocalDocumentUseCases receives it through the Domain LocalDocumentPort contract.
- Lifecycle: MainActivity retains one BoszMAppContainer instance through Compose remember.
- Presentation wiring: LocalFilesRoute receives LocalDocumentUseCases from MainActivity navigation composition.
- Existing LocalStoragePort listing and legacy preview navigation remain unchanged.
- Reader/Editor UI, Document Engine, Domain, Application, adapter behavior and dependencies: NOT MODIFIED.
- No dependency added.
- Build command: bash BoszM/tools/BoszMbuild --project android/.
- Build result: $BUILD_RESULT.
- Build exit: $BUILD_EXIT.
- Build output: $BUILD_LOG.
- Backup: $BACKUP_ROOT.
- Temporary output: $TMP_ROOT.
- CTRL-1 history: artifacts/command-history/$SESSION_ID.md.
- Adapter runtime and document operations: NOT VERIFIED.
- Updated: $(date -Iseconds).
PROGRESS_ENTRY

mv -f "$PROGRESS_TMP" "$PROGRESS_FILE"
PROGRESS_TMP=""

HISTORY_TMP="$(mktemp "$HISTORY_DIR/.$SESSION_ID.XXXXXX")"

{
    cat <<HISTORY_HEADER
# CTRL-1 | $SESSION_ID

- Timestamp: $(date -Iseconds).
- Objective: connect LOCAL AndroidLocalDocumentAdapter and Application use cases at App composition root.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: fdd5e0f6545ebd964353a88904e3ed268aad394a.
- Continues: 20261229-231744-BOSZM-LOCAL-WRITE-LIFECYCLE-01.
- Approved scope: App composition root, MainActivity navigation injection, LocalFilesRoute dependency boundary, Progress, build and CTRL-1 history.
- Files touched:
  - android/app/src/main/java/com/boszm/app/BoszMAppContainer.kt
  - android/app/src/main/java/com/boszm/app/MainActivity.kt
  - android/app/src/main/java/com/boszm/app/LocalFilesRoute.kt
  - Progress.md
  - artifacts/command-history/$SESSION_ID.md
- Dependencies: unchanged.
- Domain and Application source: unchanged.
- Adapter behavior: unchanged.
- Existing file listing and legacy preview flow: preserved.
- Build result: $BUILD_RESULT.
- Build exit: $BUILD_EXIT.
- Build output: $BUILD_LOG.
- Backup: $BACKUP_ROOT.
- Temporary output: $TMP_ROOT.
- Runtime document operations: NOT VERIFIED.
- State: GENERATED until Bosz returns execution output.

## Exact executed payload

\`\`\`bash
HISTORY_HEADER
    printf '%s\n' "$CTRL1_PAYLOAD"
    printf '%s\n' '\`\`\`'
} > "$HISTORY_TMP"

mv -f "$HISTORY_TMP" "$HISTORY_FILE"
HISTORY_TMP=""

printf 'HISTORY_CREATED=%s\n' "$HISTORY_FILE"

# ============================================================
# REPORT
# ============================================================

printf '\n===== REPORT: STATION RESULTS =====\n'
printf 'SETUP=PASS\n'
printf 'MUTATE_CONTAINER=PASS\n'
printf 'MUTATE_MAIN_ACTIVITY=PASS\n'
printf 'MUTATE_LOCAL_FILES_ROUTE=PASS\n'
printf 'MUTATE_PROGRESS=PASS\n'
printf 'MUTATE_HISTORY=PASS\n'
printf 'BUILD_RESULT=%s\n' "$BUILD_RESULT"
printf 'BUILD_EXIT=%s\n' "$BUILD_EXIT"

printf '\n===== REPORT: FILES TOUCHED =====\n'
printf '%s\n' \
    "$CONTAINER_FILE" \
    "$MAIN_FILE" \
    "$ROUTE_FILE" \
    "$PROGRESS_FILE" \
    "$HISTORY_FILE"

printf '\n===== REPORT: BACKUP =====\n'
printf '%s\n' "$BACKUP_ROOT"

printf '\n===== REPORT: BUILD OUTPUT =====\n'
tail -n 55 "$BUILD_LOG" || true

printf '\n===== REPORT: SHA256 =====\n'
sha256sum \
    "$CONTAINER_FILE" \
    "$MAIN_FILE" \
    "$ROUTE_FILE" \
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

if [ "$BUILD_RESULT" != "PASS" ]; then
    exit "$BUILD_EXIT"
fi
\`\`\`
