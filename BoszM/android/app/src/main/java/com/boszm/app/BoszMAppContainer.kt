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
