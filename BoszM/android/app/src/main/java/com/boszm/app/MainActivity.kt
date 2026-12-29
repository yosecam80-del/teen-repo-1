package com.boszm.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.ui.Modifier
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

                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = MaterialTheme.colorScheme.background
                ) {
                    Box(
                        modifier = Modifier
                            .fillMaxSize()
                            .safeDrawingPadding()
                    ) {
                        BoszMNavigation(navController)
                    }
                }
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
