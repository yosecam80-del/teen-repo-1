package com.boszm.core.application.document

/**
 * Application-owned backing store contract.
 * Implementation belongs to Infrastructure, not Domain.
 *
 * All offsets and lengths are byte-based. append() returns the starting byte offset of the appended range.
 * Implementations must not load the complete document into memory.
 */
interface DocumentBackingStore {
    suspend fun create(): String

    suspend fun append(
        storeId: String,
        bytes: ByteArray,
        offset: Int,
        length: Int
    ): Long

    suspend fun readAt(
        storeId: String,
        positionBytes: Long,
        maxBytes: Int
    ): ByteArray

    suspend fun length(storeId: String): Long

    suspend fun delete(storeId: String)

    suspend fun listStoreIds(): List<String>
}
