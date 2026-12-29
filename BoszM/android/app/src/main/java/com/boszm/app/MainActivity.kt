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
