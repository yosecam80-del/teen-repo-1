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
