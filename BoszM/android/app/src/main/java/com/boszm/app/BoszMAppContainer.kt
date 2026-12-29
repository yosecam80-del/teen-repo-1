package com.boszm.app

import android.content.Context
import com.boszm.app.storage.AndroidDocumentBackingStore
import com.boszm.app.storage.AndroidLocalDocumentAdapter
import com.boszm.core.application.document.DiskBackedDocumentEngine
import com.boszm.core.application.storage.LocalDocumentUseCases

/**
 * App composition root.
 *
 * Infrastructure được nối qua contract của Application và Domain.
 */
class BoszMAppContainer(context: Context) {

    private val appContext = context.applicationContext

    private val localDocumentPort =
        AndroidLocalDocumentAdapter(appContext)

    val localDocumentUseCases =
        LocalDocumentUseCases(localDocumentPort)

    private val documentBackingStore =
        AndroidDocumentBackingStore(appContext)

    val documentEngine =
        DiskBackedDocumentEngine(
            documents = localDocumentUseCases,
            backingStore = documentBackingStore
        )
}
