package com.boszm.core.application.storage

import com.boszm.core.domain.storage.LocalStorageEntry
import com.boszm.core.domain.storage.LocalStoragePort
import com.boszm.core.domain.storage.LocalStorageResult

class GetLocalStorageRoot(
    private val storage: LocalStoragePort
) {
    suspend operator fun invoke(): LocalStorageResult<LocalStorageEntry?> =
        storage.currentRoot()
}

class ConnectLocalStorage(
    private val storage: LocalStoragePort
) {
    suspend operator fun invoke(
        treeUri: String,
        persistableGrant: Boolean,
        canRead: Boolean,
        canWrite: Boolean
    ): LocalStorageResult<LocalStorageEntry> =
        storage.connect(treeUri, persistableGrant, canRead, canWrite)
}

class ListLocalStorageChildren(
    private val storage: LocalStoragePort
) {
    suspend operator fun invoke(
        parentReference: String
    ) = storage.listChildren(parentReference)
}


class ReadLocalTextPreview(
    private val storage: LocalStoragePort
) {
    suspend operator fun invoke(
        reference: String
    ) = storage.readTextPreview(reference, MAX_PREVIEW_BYTES)

    private companion object {
        const val MAX_PREVIEW_BYTES = 1024 * 1024
    }
}
