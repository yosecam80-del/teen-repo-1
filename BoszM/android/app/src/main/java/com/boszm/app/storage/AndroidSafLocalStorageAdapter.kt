package com.boszm.app.storage

import android.content.Context
import android.content.Intent
import android.net.Uri
import android.provider.DocumentsContract
import android.database.Cursor
import com.boszm.core.domain.storage.LocalStorageCapability
import com.boszm.core.domain.storage.LocalStorageEntry
import com.boszm.core.domain.storage.LocalStorageFailure
import com.boszm.core.domain.storage.LocalStoragePort
import com.boszm.core.domain.storage.LocalStorageResult
import com.boszm.core.domain.storage.LocalStorageTextPreview
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.io.FileNotFoundException
import java.io.IOException

class AndroidSafLocalStorageAdapter(context: Context) : LocalStoragePort {

    private val appContext = context.applicationContext
    private val resolver = appContext.contentResolver
    private val preferences = appContext.getSharedPreferences(
        "boszm_local_storage",
        Context.MODE_PRIVATE
    )

    private val projection = arrayOf(
        DocumentsContract.Document.COLUMN_DOCUMENT_ID,
        DocumentsContract.Document.COLUMN_DISPLAY_NAME,
        DocumentsContract.Document.COLUMN_MIME_TYPE,
        DocumentsContract.Document.COLUMN_SIZE,
        DocumentsContract.Document.COLUMN_LAST_MODIFIED,
        DocumentsContract.Document.COLUMN_FLAGS
    )

    override suspend fun currentRoot(): LocalStorageResult<LocalStorageEntry?> =
        onIo {
            val raw = preferences.getString(KEY_TREE_URI, null)
                ?: return@onIo LocalStorageResult.Success<LocalStorageEntry?>(null)

            val treeUri = Uri.parse(raw)
            if (!hasReadGrant(treeUri)) {
                return@onIo LocalStorageResult.Failure(
                    LocalStorageFailure.PERMISSION_REVOKED,
                    "Quyền truy cập thư mục đã mất hoặc bị thu hồi."
                )
            }

            val documentId = DocumentsContract.getTreeDocumentId(treeUri)
            when (val result = queryEntry(treeUri, documentId, null)) {
                is LocalStorageResult.Success ->
                    LocalStorageResult.Success<LocalStorageEntry?>(result.value)
                is LocalStorageResult.Failure -> result
            }
        }

    override suspend fun connect(
        treeUri: String,
        persistableGrant: Boolean,
        canRead: Boolean,
        canWrite: Boolean
    ): LocalStorageResult<LocalStorageEntry> = onIo {
        val uri = Uri.parse(treeUri)

        if (uri.scheme != "content" || !DocumentsContract.isTreeUri(uri)) {
            return@onIo LocalStorageResult.Failure(
                LocalStorageFailure.INVALID_REFERENCE,
                "Địa chỉ thư mục SAF không hợp lệ."
            )
        }

        if (!persistableGrant || !canRead) {
            return@onIo LocalStorageResult.Failure(
                LocalStorageFailure.ACCESS_DENIED,
                "Nguồn không cấp quyền đọc lâu dài."
            )
        }

        var grantFlags = Intent.FLAG_GRANT_READ_URI_PERMISSION
        if (canWrite) {
            grantFlags = grantFlags or Intent.FLAG_GRANT_WRITE_URI_PERMISSION
        }

        resolver.takePersistableUriPermission(uri, grantFlags)

        val rootId = DocumentsContract.getTreeDocumentId(uri)
        when (val result = queryEntry(uri, rootId, null)) {
            is LocalStorageResult.Success -> {
                preferences.edit().putString(KEY_TREE_URI, uri.toString()).apply()
                result
            }
            is LocalStorageResult.Failure -> result
        }
    }

    override suspend fun listChildren(
        parentReference: String
    ): LocalStorageResult<List<LocalStorageEntry>> = onIo {
        val raw = preferences.getString(KEY_TREE_URI, null)
            ?: return@onIo LocalStorageResult.Failure(
                LocalStorageFailure.PERMISSION_REVOKED,
                "Chưa kết nối nguồn LOCAL."
            )

        val treeUri = Uri.parse(raw)
        if (!hasReadGrant(treeUri)) {
            return@onIo LocalStorageResult.Failure(
                LocalStorageFailure.PERMISSION_REVOKED,
                "Quyền truy cập đã bị thu hồi."
            )
        }

        val parentUri = Uri.parse(parentReference)
        if (
            !DocumentsContract.isTreeUri(parentUri) ||
            parentUri.authority != treeUri.authority ||
            DocumentsContract.getTreeDocumentId(parentUri) !=
                DocumentsContract.getTreeDocumentId(treeUri)
        ) {
            return@onIo LocalStorageResult.Failure(
                LocalStorageFailure.INVALID_REFERENCE,
                "Tài nguyên không thuộc cây thư mục LOCAL đang kết nối."
            )
        }

        val parentId = DocumentsContract.getDocumentId(parentUri)
        val childrenUri = DocumentsContract.buildChildDocumentsUriUsingTree(
            treeUri,
            parentId
        )

        val cursor = resolver.query(childrenUri, projection, null, null, null)
            ?: return@onIo LocalStorageResult.Failure(
                LocalStorageFailure.PROVIDER_UNAVAILABLE,
                "Provider không trả về danh sách."
            )

        cursor.use {
            val entries = mutableListOf<LocalStorageEntry>()
            while (it.moveToNext()) {
                entries += mapEntry(treeUri, parentUri.toString(), it)
            }
            LocalStorageResult.Success(entries)
        }
    }

    override suspend fun readTextPreview(
        reference: String,
        maxBytes: Int
    ): LocalStorageResult<LocalStorageTextPreview> = onIo {
        val raw = preferences.getString(KEY_TREE_URI, null)
            ?: return@onIo LocalStorageResult.Failure(
                LocalStorageFailure.PERMISSION_REVOKED,
                "Chưa kết nối nguồn LOCAL."
            )

        val treeUri = Uri.parse(raw)
        if (!hasReadGrant(treeUri)) {
            return@onIo LocalStorageResult.Failure(
                LocalStorageFailure.PERMISSION_REVOKED,
                "Quyền truy cập đã bị thu hồi."
            )
        }

        val documentUri = Uri.parse(reference)
        if (
            documentUri.scheme != "content" ||
            documentUri.authority != treeUri.authority ||
            !DocumentsContract.isTreeUri(documentUri) ||
            DocumentsContract.getTreeDocumentId(documentUri) !=
                DocumentsContract.getTreeDocumentId(treeUri)
        ) {
            return@onIo LocalStorageResult.Failure(
                LocalStorageFailure.INVALID_REFERENCE,
                "Tệp không thuộc cây thư mục LOCAL đang kết nối."
            )
        }

        val documentId = DocumentsContract.getDocumentId(documentUri)
        when (val metadata = queryEntry(treeUri, documentId, null)) {
            is LocalStorageResult.Failure -> return@onIo metadata
            is LocalStorageResult.Success -> {
                if (metadata.value.isDirectory) {
                    return@onIo LocalStorageResult.Failure(
                        LocalStorageFailure.UNSUPPORTED,
                        "Chỉ hỗ trợ xem trước tệp, không hỗ trợ thư mục."
                    )
                }
            }
        }

        val stream = resolver.openInputStream(documentUri)
            ?: return@onIo LocalStorageResult.Failure(
                LocalStorageFailure.PROVIDER_UNAVAILABLE,
                "Provider không mở được nội dung tệp."
            )

        stream.use {
            readUtf8Preview(it, maxBytes)
        }
    }

    private fun hasReadGrant(uri: Uri): Boolean =
        resolver.persistedUriPermissions.any {
            it.uri == uri && it.isReadPermission
        }

    private fun queryEntry(
        treeUri: Uri,
        documentId: String,
        parentReference: String?
    ): LocalStorageResult<LocalStorageEntry> {
        val documentUri = DocumentsContract.buildDocumentUriUsingTree(
            treeUri,
            documentId
        )
        val cursor = resolver.query(documentUri, projection, null, null, null)
            ?: return LocalStorageResult.Failure(
                LocalStorageFailure.PROVIDER_UNAVAILABLE,
                "Provider không trả về metadata."
            )

        cursor.use {
            if (!it.moveToFirst()) {
                return LocalStorageResult.Failure(
                    LocalStorageFailure.NOT_FOUND,
                    "Thư mục không còn tồn tại."
                )
            }
            return LocalStorageResult.Success(
                mapEntry(treeUri, parentReference, it)
            )
        }
    }

    private fun mapEntry(
        treeUri: Uri,
        parentReference: String?,
        cursor: Cursor
    ): LocalStorageEntry {
        val documentId = cursor.getString(
            cursor.getColumnIndexOrThrow(
                DocumentsContract.Document.COLUMN_DOCUMENT_ID
            )
        )
        val displayName = cursor.getString(
            cursor.getColumnIndexOrThrow(
                DocumentsContract.Document.COLUMN_DISPLAY_NAME
            )
        ) ?: "Không có tên"

        val mimeType = cursor.getString(
            cursor.getColumnIndexOrThrow(
                DocumentsContract.Document.COLUMN_MIME_TYPE
            )
        )
        val flagsIndex = cursor.getColumnIndex(
            DocumentsContract.Document.COLUMN_FLAGS
        )
        val flags = if (flagsIndex >= 0 && !cursor.isNull(flagsIndex)) {
            cursor.getInt(flagsIndex)
        } else {
            0
        }

        val isDirectory =
            mimeType == DocumentsContract.Document.MIME_TYPE_DIR

        val capabilities = buildSet {
            add(LocalStorageCapability.READ)
            add(LocalStorageCapability.METADATA)
            if (isDirectory) add(LocalStorageCapability.LIST)
            if (
                isDirectory &&
                flags and DocumentsContract.Document.FLAG_DIR_SUPPORTS_CREATE != 0
            ) add(LocalStorageCapability.CREATE)
            if (
                flags and DocumentsContract.Document.FLAG_SUPPORTS_WRITE != 0
            ) add(LocalStorageCapability.WRITE)
            if (
                flags and DocumentsContract.Document.FLAG_SUPPORTS_RENAME != 0
            ) add(LocalStorageCapability.RENAME)
            if (
                flags and DocumentsContract.Document.FLAG_SUPPORTS_DELETE != 0
            ) add(LocalStorageCapability.DELETE)
            if (
                flags and DocumentsContract.Document.FLAG_SUPPORTS_COPY != 0
            ) add(LocalStorageCapability.COPY)
            if (
                flags and DocumentsContract.Document.FLAG_SUPPORTS_MOVE != 0
            ) add(LocalStorageCapability.MOVE)
        }

        val sizeIndex = cursor.getColumnIndex(
            DocumentsContract.Document.COLUMN_SIZE
        )
        val size = if (sizeIndex >= 0 && !cursor.isNull(sizeIndex)) {
            cursor.getLong(sizeIndex)
        } else {
            null
        }

        val modifiedIndex = cursor.getColumnIndex(
            DocumentsContract.Document.COLUMN_LAST_MODIFIED
        )
        val modified = if (
            modifiedIndex >= 0 && !cursor.isNull(modifiedIndex)
        ) {
            cursor.getLong(modifiedIndex)
        } else {
            null
        }

        val reference = DocumentsContract.buildDocumentUriUsingTree(
            treeUri,
            documentId
        ).toString()

        return LocalStorageEntry(
            reference = reference,
            parentReference = parentReference,
            displayName = displayName,
            mimeType = mimeType,
            isDirectory = isDirectory,
            sizeBytes = size,
            lastModifiedEpochMillis = modified,
            capabilities = capabilities
        )
    }

    private suspend fun <T> onIo(
        block: () -> LocalStorageResult<T>
    ): LocalStorageResult<T> = withContext(Dispatchers.IO) {
        try {
            block()
        } catch (e: SecurityException) {
            LocalStorageResult.Failure(
                LocalStorageFailure.ACCESS_DENIED,
                e.message
            )
        } catch (e: FileNotFoundException) {
            LocalStorageResult.Failure(
                LocalStorageFailure.NOT_FOUND,
                e.message
            )
        } catch (e: UnsupportedOperationException) {
            LocalStorageResult.Failure(
                LocalStorageFailure.UNSUPPORTED,
                e.message
            )
        } catch (e: IllegalArgumentException) {
            LocalStorageResult.Failure(
                LocalStorageFailure.INVALID_REFERENCE,
                e.message
            )
        } catch (e: IOException) {
            LocalStorageResult.Failure(
                LocalStorageFailure.IO_ERROR,
                e.message
            )
        } catch (e: Exception) {
            LocalStorageResult.Failure(
                LocalStorageFailure.PROVIDER_UNAVAILABLE,
                e.message
            )
        }
    }

    private companion object {
        const val KEY_TREE_URI = "selected_tree_uri"
    }
}
