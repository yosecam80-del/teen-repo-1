package com.boszm.core.domain.storage

enum class LocalStorageCapability {
    LIST,
    READ,
    CREATE,
    WRITE,
    RENAME,
    DELETE,
    COPY,
    MOVE,
    METADATA
}

enum class LocalStorageFailure {
    ACCESS_DENIED,
    PERMISSION_REVOKED,
    NOT_FOUND,
    UNSUPPORTED,
    PROVIDER_UNAVAILABLE,
    INVALID_REFERENCE,
    IO_ERROR
}

data class LocalStorageEntry(
    val reference: String,
    val parentReference: String?,
    val displayName: String,
    val mimeType: String?,
    val isDirectory: Boolean,
    val sizeBytes: Long?,
    val lastModifiedEpochMillis: Long?,
    val capabilities: Set<LocalStorageCapability>
)

data class LocalStorageTextPreview(
    val content: String,
    val truncated: Boolean,
    val bytesRead: Int
)

sealed interface LocalStorageResult<out T> {
    data class Success<T>(val value: T) : LocalStorageResult<T>
    data class Failure(
        val reason: LocalStorageFailure,
        val detail: String? = null
    ) : LocalStorageResult<Nothing>
}

interface LocalStoragePort {
    suspend fun currentRoot(): LocalStorageResult<LocalStorageEntry?>

    suspend fun connect(
        treeUri: String,
        persistableGrant: Boolean,
        canRead: Boolean,
        canWrite: Boolean
    ): LocalStorageResult<LocalStorageEntry>

    suspend fun listChildren(
        parentReference: String
    ): LocalStorageResult<List<LocalStorageEntry>>

    suspend fun readTextPreview(
        reference: String,
        maxBytes: Int
    ): LocalStorageResult<LocalStorageTextPreview>
}
