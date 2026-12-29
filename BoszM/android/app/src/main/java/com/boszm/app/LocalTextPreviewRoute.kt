package com.boszm.app

import androidx.activity.compose.BackHandler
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
import androidx.compose.foundation.text.selection.SelectionContainer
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
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.boszm.app.storage.AndroidLocalStorageAdapter
import com.boszm.core.application.storage.ReadLocalTextPreview
import com.boszm.core.domain.storage.LocalStorageFailure
import com.boszm.core.domain.storage.LocalStorageResult
import com.boszm.core.domain.storage.LocalStorageTextPreview
import kotlinx.coroutines.launch

private val PreviewBackground = Color(0xFF050607)
private val PreviewSurface = Color(0xFF111619)
private val PreviewGreen = Color(0xFF8BE28B)
private val PreviewMuted = Color(0xFF9AA6A0)
private val PreviewGold = Color(0xFFE0C36B)

@Composable
fun LocalTextPreviewRoute(
    reference: String,
    displayName: String,
    onBack: () -> Unit,
    onHome: () -> Unit
) {
    val context = LocalContext.current
    val adapter = remember(context) { AndroidLocalStorageAdapter(context) }
    val readPreview = remember(adapter) { ReadLocalTextPreview(adapter) }
    val scope = rememberCoroutineScope()

    var loading by remember { mutableStateOf(true) }
    var failure by remember { mutableStateOf<LocalStorageFailure?>(null) }
    var preview by remember { mutableStateOf<LocalStorageTextPreview?>(null) }

    fun load() {
        scope.launch {
            loading = true
            failure = null
            preview = null
            when (val result = readPreview(reference)) {
                is LocalStorageResult.Success -> preview = result.value
                is LocalStorageResult.Failure -> failure = result.reason
            }
            loading = false
        }
    }

    BackHandler(onBack = onBack)

    LaunchedEffect(reference) {
        load()
    }

    Surface(
        modifier = Modifier.fillMaxSize(),
        color = PreviewBackground
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(horizontal = 18.dp, vertical = 16.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    "BOSZM",
                    color = Color.White,
                    fontSize = 20.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 2.sp,
                    modifier = Modifier.clickable(onClick = onHome)
                )
                Spacer(modifier = Modifier.weight(1f))
                Text(
                    "XEM TỆP",
                    color = PreviewGreen,
                    fontSize = 12.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 1.3.sp
                )
            }

            Text(
                displayName,
                color = Color.White,
                fontSize = 17.sp,
                fontWeight = FontWeight.SemiBold
            )

            when {
                loading -> Text(
                    "Đang đọc bản xem trước…",
                    color = PreviewMuted
                )

                failure != null -> Card(
                    colors = CardDefaults.cardColors(
                        containerColor = PreviewSurface
                    ),
                    shape = RoundedCornerShape(14.dp)
                ) {
                    Column(
                        modifier = Modifier.padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Text(
                            previewFailureMessage(failure!!),
                            color = PreviewGold
                        )
                        Text(
                            "Nội dung gốc không bị thay đổi.",
                            color = PreviewMuted,
                            fontSize = 12.sp
                        )
                    }
                }

                preview != null -> {
                    if (preview!!.truncated) {
                        Text(
                            "Đã giới hạn bản xem trước ở 1 MiB.",
                            color = PreviewGold,
                            fontSize = 12.sp
                        )
                    }

                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        colors = CardDefaults.cardColors(
                            containerColor = PreviewSurface
                        ),
                        shape = RoundedCornerShape(14.dp)
                    ) {
                        SelectionContainer {
                            Text(
                                preview!!.content.ifEmpty {
                                    "Tệp không có nội dung văn bản."
                                },
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(14.dp),
                                color = Color(0xFFE1E8E3),
                                fontFamily = FontFamily.Monospace,
                                fontSize = 12.sp,
                                lineHeight = 18.sp
                            )
                        }
                    }
                }
            }
        }
    }
}

private fun previewFailureMessage(reason: LocalStorageFailure): String =
    when (reason) {
        LocalStorageFailure.ACCESS_DENIED ->
            "Nguồn lưu trữ từ chối quyền đọc."
        LocalStorageFailure.PERMISSION_REVOKED ->
            "Quyền truy cập đã mất hoặc bị thu hồi."
        LocalStorageFailure.NOT_FOUND ->
            "Tệp không còn tồn tại."
        LocalStorageFailure.UNSUPPORTED ->
            "Không thể xem trước tệp này. Chỉ hỗ trợ văn bản UTF-8."
        LocalStorageFailure.PROVIDER_UNAVAILABLE ->
            "Nguồn lưu trữ hiện không khả dụng."
        LocalStorageFailure.INVALID_REFERENCE ->
            "Địa chỉ tệp không hợp lệ."
        LocalStorageFailure.IO_ERROR ->
            "Đã xảy ra lỗi khi đọc nội dung tệp."
    }
