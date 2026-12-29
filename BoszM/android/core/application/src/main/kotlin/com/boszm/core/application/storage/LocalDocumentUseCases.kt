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

/**
 * Kết quả quan sát được của một lần gọi use case.
 *
 * operationId do Application tạo, không dùng sessionId của provider
 * thay cho định danh nghiệp vụ.
 */
data class LocalDocumentOperation<T>(
    val operationId: String,
    val kind: LocalDocumentOperationKind,
    val reference: LocalDocumentReference?,
    val startedAtEpochMillis: Long,
    val completedAtEpochMillis: Long,
    val result: LocalDocumentResult<T>
)

/**
 * Điều phối vòng đời document session mà không phụ thuộc Android,
 * filesystem implementation hoặc SAF.
 *
 * Provider vẫn là nơi có thẩm quyền xác minh permission, capability,
 * revision và semantics thực tế của thao tác.
 *
 * CancellationException và exception ngoài hợp đồng được truyền lên,
 * không bị chuyển thành kết quả thành công hoặc lỗi giả.
 */
class LocalDocumentUseCases(
    private val documents: LocalDocumentPort,
    private val clock: Clock = Clock.systemUTC(),
    private val newOperationId: () -> String = {
        UUID.randomUUID().toString()
    }
) {
    private val readReferences =
        ConcurrentHashMap<String, LocalDocumentReference>()

    private val writeReferences =
        ConcurrentHashMap<String, LocalDocumentReference>()

    suspend fun openRead(
        reference: LocalDocumentReference
    ): LocalDocumentOperation<LocalDocumentReadSession> =
        execute(LocalDocumentOperationKind.OPEN_READ, reference) {
            val result = documents.openRead(reference)
            if (result is LocalDocumentResult.Success) {
                readReferences[result.value.sessionId] = reference
            }
            result
        }

    suspend fun readNext(
        sessionId: String,
        maxBytes: Int
    ): LocalDocumentOperation<LocalDocumentReadChunk> =
        execute(
            LocalDocumentOperationKind.READ_NEXT,
            readReferences[sessionId]
        ) {
            if (maxBytes <= 0) {
                invalidArgument("maxBytes phải lớn hơn 0.")
            } else {
                documents.readNext(sessionId, maxBytes)
            }
        }

    suspend fun readAt(
        sessionId: String,
        positionBytes: Long,
        maxBytes: Int
    ): LocalDocumentOperation<LocalDocumentReadChunk> =
        execute(
            LocalDocumentOperationKind.READ_AT,
            readReferences[sessionId]
        ) {
            if (positionBytes < 0L || maxBytes <= 0) {
                invalidArgument(
                    "positionBytes không được âm và maxBytes phải lớn hơn 0."
                )
            } else {
                documents.readAt(sessionId, positionBytes, maxBytes)
            }
        }

    suspend fun closeRead(
        sessionId: String
    ): LocalDocumentOperation<Unit> =
        execute(
            LocalDocumentOperationKind.CLOSE_READ,
            readReferences[sessionId]
        ) {
            val result = documents.closeRead(sessionId)
            if (result is LocalDocumentResult.Success) {
                readReferences.remove(sessionId)
            }
            result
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
