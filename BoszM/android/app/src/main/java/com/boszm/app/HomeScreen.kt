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
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                Column(horizontalAlignment = Alignment.Start) {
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

                Column {
                    Text(
                        text = "BOSZM",
                        color = Color.White,
                        fontSize = 25.sp,
                        fontWeight = FontWeight.Bold,
                        letterSpacing = 3.sp,
                        modifier = Modifier.clickable { }
                    )
                    Text(
                        text = "COSMIC PORTAL",
                        color = MutedText,
                        fontSize = 9.sp,
                        letterSpacing = 2.5.sp
                    )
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
    onBack: () -> Unit,
    onHome: () -> Unit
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
                    text = "‹  Quay lại",
                    color = PortalGreen,
                    modifier = Modifier.clickable(onClick = onBack)
                )
            }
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
