package com.boszm.core.application.storage

import com.boszm.core.domain.storage.LocalDocumentPort
import com.boszm.core.domain.storage.LocalDocumentReference
import com.boszm.core.domain.storage.LocalDocumentRevision
import com.boszm.core.domain.storage.LocalDocumentReadChunk
import com.boszm.core.domain.storage.LocalDocumentReadSession
import com.boszm.core.domain.storage.LocalDocumentWriteCommit
import com.boszm.core.domain.storage.LocalDocumentWriteProgress
import com.boszm.core.domain.storage.LocalDocumentWriteSession
import com.boszm.core.domain.storage.LocalDocumentResult
import com.boszm.core.domain.storage.LocalDocumentFailure
import java.time.Clock
import java.util.UUID
import java.util.concurrent.ConcurrentHashMap

enum class LocalDocumentOperationKind {
    OPEN_READ,
    READ_NEXT,
    READ_AT,
    CLOSE_READ,
    BEGIN_WRITE,
    WRITE_CHUNK,
    COMMIT_WRITE,
    ABORT_WRITE
}

data class LocalDocumentOperation<T>(
    val operationId: String,
    val kind: LocalDocumentOperationKind,
    val reference: LocalDocumentReference?,
    val startedAtEpochMillis: Long,
    val completedAtEpochMillis: Long,
    val result: LocalDocumentResult<T>
)

private data class LocalDocumentReadContext(
    val reference: LocalDocumentReference,
    val maxChunkBytes: Int
)

class LocalDocumentUseCases(
    private val documents: LocalDocumentPort,
    private val clock: Clock = Clock.systemUTC(),
    private val newOperationId: () -> String = {
        UUID.randomUUID().toString()
    }
) {
    private val readSessions =
        ConcurrentHashMap<String, LocalDocumentReadContext>()

    private val writeReferences =
        ConcurrentHashMap<String, LocalDocumentReference>()

    suspend fun openRead(
        reference: LocalDocumentReference
    ): LocalDocumentOperation<LocalDocumentReadSession> =
        execute(LocalDocumentOperationKind.OPEN_READ, reference) {
            val result = documents.openRead(reference)
            if (result is LocalDocumentResult.Success) {
                readSessions[result.value.sessionId] =
                    LocalDocumentReadContext(
                        reference = reference,
                        maxChunkBytes = result.value.maxChunkBytes
                    )
            }
            result
        }

    suspend fun readNext(
        sessionId: String,
        maxBytes: Int
    ): LocalDocumentOperation<LocalDocumentReadChunk> {
        val session = readSessions[sessionId]

        return execute(
            LocalDocumentOperationKind.READ_NEXT,
            session?.reference
        ) {
            when {
                maxBytes <= 0 -> invalidArgument(
                    "maxBytes phải lớn hơn 0."
                )

                session != null && maxBytes > session.maxChunkBytes ->
                    invalidArgument(
                        "maxBytes vượt giới hạn maxChunkBytes " +
                            "của session (${session.maxChunkBytes})."
                    )

                else -> documents.readNext(sessionId, maxBytes)
            }
        }
    }

    suspend fun readAt(
        sessionId: String,
        positionBytes: Long,
        maxBytes: Int
    ): LocalDocumentOperation<LocalDocumentReadChunk> {
        val session = readSessions[sessionId]

        return execute(
            LocalDocumentOperationKind.READ_AT,
            session?.reference
        ) {
            when {
                positionBytes < 0L -> invalidArgument(
                    "positionBytes không được âm."
                )

                maxBytes <= 0 -> invalidArgument(
                    "maxBytes phải lớn hơn 0."
                )

                session != null && maxBytes > session.maxChunkBytes ->
                    invalidArgument(
                        "maxBytes vượt giới hạn maxChunkBytes " +
                            "của session (${session.maxChunkBytes})."
                    )

                else -> documents.readAt(
                    sessionId,
                    positionBytes,
                    maxBytes
                )
            }
        }
    }

    suspend fun closeRead(
        sessionId: String
    ): LocalDocumentOperation<Unit> {
        val session = readSessions[sessionId]

        return execute(
            LocalDocumentOperationKind.CLOSE_READ,
            session?.reference
        ) {
            val result = documents.closeRead(sessionId)
            if (result is LocalDocumentResult.Success) {
                readSessions.remove(sessionId)
            }
            result
        }
    }

    suspend fun beginWrite(
        reference: LocalDocumentReference,
        expectedRevision: LocalDocumentRevision
    ): LocalDocumentOperation<LocalDocumentWriteSession> =
        execute(LocalDocumentOperationKind.BEGIN_WRITE, reference) {
            val result = documents.beginWrite(reference, expectedRevision)
            if (result is LocalDocumentResult.Success) {
                writeReferences[result.value.sessionId] = reference
            }
            result
        }

    suspend fun writeChunk(
        sessionId: String,
        bytes: ByteArray,
        offset: Int,
        length: Int
    ): LocalDocumentOperation<LocalDocumentWriteProgress> =
        execute(
            LocalDocumentOperationKind.WRITE_CHUNK,
            writeReferences[sessionId]
        ) {
            if (
                offset < 0 ||
                length <= 0 ||
                offset > bytes.size ||
                length > bytes.size - offset
            ) {
                invalidArgument(
                    "offset và length nằm ngoài vùng dữ liệu được cung cấp."
                )
            } else {
                documents.writeChunk(sessionId, bytes, offset, length)
            }
        }

    suspend fun commitWrite(
        sessionId: String
    ): LocalDocumentOperation<LocalDocumentWriteCommit> =
        execute(
            LocalDocumentOperationKind.COMMIT_WRITE,
            writeReferences[sessionId]
        ) {
            val result = documents.commitWrite(sessionId)
            if (result is LocalDocumentResult.Success) {
                writeReferences.remove(sessionId)
            }
            result
        }

    suspend fun abortWrite(
        sessionId: String
    ): LocalDocumentOperation<Unit> =
        execute(
            LocalDocumentOperationKind.ABORT_WRITE,
            writeReferences[sessionId]
        ) {
            val result = documents.abortWrite(sessionId)
            if (result is LocalDocumentResult.Success) {
                writeReferences.remove(sessionId)
            }
            result
        }

    private suspend fun <T> execute(
        kind: LocalDocumentOperationKind,
        reference: LocalDocumentReference?,
        action: suspend () -> LocalDocumentResult<T>
    ): LocalDocumentOperation<T> {
        val operationId = newOperationId()
        val startedAt = clock.millis()
        val result = action()
        val completedAt = clock.millis()

        return LocalDocumentOperation(
            operationId = operationId,
            kind = kind,
            reference = reference,
            startedAtEpochMillis = startedAt,
            completedAtEpochMillis = completedAt,
            result = result
        )
    }

    private fun <T> invalidArgument(
        detail: String
    ): LocalDocumentResult<T> =
        LocalDocumentResult.Failure(
            reason = LocalDocumentFailure.INVALID_ARGUMENT,
            detail = detail
        )
}
