package com.boszm.app

import android.app.Activity
import android.content.ActivityNotFoundException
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

@Composable
fun LocalFilesRoute(onBack: () -> Unit) {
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
                    text = "‹  Quay lại",
                    color = LocalGreen,
                    modifier = Modifier.clickable { goBack() }
                )
                Spacer(modifier = Modifier.weight(1f))
                Text(
                    text = "TỆP LOCAL",
                    color = Color.White,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 1.5.sp
                )
                Spacer(modifier = Modifier.weight(1f))
                Text(
                    text = "↻",
                    color = LocalGreen,
                    fontSize = 22.sp,
                    modifier = Modifier.clickable {
                        scope.launch {
                            stack.lastOrNull()?.let { loadChildren(it) } ?: loadRoot()
                        }
                    }
                )
            }

            Card(
                colors = CardDefaults.cardColors(containerColor = LocalSurface),
                shape = RoundedCornerShape(18.dp),
                border = CardDefaults.outlinedCardBorder().copy(
                    brush = androidx.compose.ui.graphics.SolidColor(LocalBorder)
                )
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(18.dp),
                    verticalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text("◈", color = LocalGreen, fontSize = 24.sp)
                        Column(
                            modifier = Modifier.padding(start = 12.dp),
                            verticalArrangement = Arrangement.spacedBy(2.dp)
                        ) {
                            Text(
                                "NGUỒN LƯU TRỮ LOCAL",
                                color = Color.White,
                                fontWeight = FontWeight.SemiBold,
                                letterSpacing = 0.8.sp
                            )
                            Text(
                                if (stack.isNotEmpty()) "Đã kết nối" else "Chưa kết nối",
                                color = if (stack.isNotEmpty()) LocalGreen else LocalGold,
                                fontSize = 12.sp
                            )
                        }
                    }

                    if (stack.isNotEmpty()) {
                        Text(
                            stack.first().displayName,
                            color = LocalMuted,
                            fontSize = 12.sp
                        )
                    } else {
                        Text(
                            "Chọn một thư mục mà BoszM được phép truy cập. Ứng dụng chỉ duyệt bên trong vị trí đã chọn.",
                            color = LocalMuted,
                            fontSize = 12.sp
                        )
                    }

                    Text(
                        when {
                            Build.VERSION.SDK_INT < Build.VERSION_CODES.R ->
                                "Thiết bị sử dụng quyền SAF."
                            fullAccessGranted ->
                                "Đã bật quyền truy cập toàn bộ bộ nhớ dùng chung."
                            else ->
                                "Chưa bật quyền truy cập toàn bộ bộ nhớ dùng chung."
                        },
                        color = if (fullAccessGranted) LocalGreen else LocalMuted,
                        fontSize = 12.sp
                    )

                    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
                        Surface(
                            color = Color(0xFF183025),
                            shape = RoundedCornerShape(12.dp),
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable { requestFullAccess() }
                        ) {
                            Text(
                                if (fullAccessGranted)
                                    "⚙  QUẢN LÝ QUYỀN TOÀN BỘ TỆP"
                                else
                                    "🔓  CẤP QUYỀN TOÀN BỘ TỆP",
                                color = LocalGreen,
                                fontWeight = FontWeight.SemiBold,
                                modifier = Modifier.padding(15.dp)
                            )
                        }
                    }

                    Surface(
                        color = Color(0xFF183025),
                        shape = RoundedCornerShape(12.dp),
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable { chooseLocation() }
                    ) {
                        Text(
                            if (stack.isEmpty())
                                "＋  CHỌN THƯ MỤC RIÊNG (SAF)"
                            else
                                "↻  ĐỔI THƯ MỤC RIÊNG (SAF)",
                            color = LocalGreen,
                            fontWeight = FontWeight.SemiBold,
                            modifier = Modifier.padding(15.dp)
                        )
                    }
                }
            }

            if (stack.isNotEmpty()) {
                Column(verticalArrangement = Arrangement.spacedBy(7.dp)) {
                    Text(
                        "VỊ TRÍ ĐANG DUYỆT",
                        color = LocalMuted,
                        fontSize = 10.sp,
                        letterSpacing = 1.2.sp
                    )
                    Text(
                        stack.joinToString("  /  ") { it.displayName },
                        color = Color.White,
                        fontSize = 14.sp,
                        fontWeight = FontWeight.Medium
                    )
                }

                Text(
                    "NỘI DUNG",
                    color = LocalGreen,
                    fontSize = 11.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 1.4.sp
                )

                when {
                    loading -> Text("Đang đọc nội dung…", color = LocalMuted)
                    failure != null -> {
                        Card(
                            colors = CardDefaults.cardColors(containerColor = LocalSurface),
                            shape = RoundedCornerShape(14.dp)
                        ) {
                            Column(
                                modifier = Modifier.padding(16.dp),
                                verticalArrangement = Arrangement.spacedBy(8.dp)
                            ) {
                                Text(
                                    failureMessage(failure!!),
                                    color = Color(0xFFE6B86A)
                                )
                                Text(
                                    "Thử kết nối lại vị trí lưu trữ.",
                                    color = LocalMuted,
                                    fontSize = 12.sp
                                )
                            }
                        }
                    }
                    entries.isEmpty() -> Text(
                        "Thư mục này chưa có nội dung.",
                        color = LocalMuted
                    )
                    else -> {
                        val sorted = entries.sortedWith(
                            compareByDescending<LocalStorageEntry> { it.isDirectory }
                                .thenBy { it.displayName.lowercase() }
                        )
                        sorted.forEach { entry ->
                            Row(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .clickable(enabled = entry.isDirectory) {
                                        stack = stack + entry
                                        scope.launch { loadChildren(entry) }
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
            } else if (loading) {
                Text("Đang kiểm tra nguồn LOCAL…", color = LocalMuted)
            } else {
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

private fun failureMessage(reason: LocalStorageFailure): String =
    when (reason) {
        LocalStorageFailure.ACCESS_DENIED -> "Nguồn từ chối quyền truy cập."
        LocalStorageFailure.PERMISSION_REVOKED -> "Quyền truy cập đã mất hoặc bị thu hồi."
        LocalStorageFailure.NOT_FOUND -> "Thư mục hoặc tài nguyên không còn tồn tại."
        LocalStorageFailure.UNSUPPORTED -> "Provider không hỗ trợ yêu cầu này."
        LocalStorageFailure.PROVIDER_UNAVAILABLE -> "Provider hiện không khả dụng."
        LocalStorageFailure.INVALID_REFERENCE -> "Địa chỉ tài nguyên không hợp lệ."
        LocalStorageFailure.IO_ERROR -> "Lỗi đọc dữ liệu từ nguồn lưu trữ."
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
        .ifBlank { "Tệp" }
}
