package com.boszm.core.application.document

import com.boszm.core.application.storage.LocalDocumentUseCases
import com.boszm.core.domain.storage.LocalDocumentReference
import com.boszm.core.domain.storage.LocalDocumentRevision
import com.boszm.core.domain.storage.LocalDocumentResult
import com.boszm.core.domain.storage.LocalDocumentWriteCommit
import java.nio.charset.StandardCharsets
import java.util.concurrent.CancellationException
import java.util.concurrent.ConcurrentHashMap

sealed interface DocumentEngineResult<out T> {
    data class Success<T>(val value: T) : DocumentEngineResult<T>

    data class Failure(
        val reason: String,
        val detail: String? = null
    ) : DocumentEngineResult<Nothing>
}

data class EngineDocument(
    val sessionId: String,
    val reference: LocalDocumentReference,
    val displayName: String,
    val mimeType: String?,
    val sizeBytes: Long?,
    val revision: LocalDocumentRevision,
    val maxChunkBytes: Int
)

data class DocumentViewport(
    val text: String,
    val startPositionBytes: Long,
    val endPositionBytes: Long,
    val cachedBytes: Long,
    val sourceSizeBytes: Long?,
    val endOfDocument: Boolean,
    val indexedLineCount: Long,
    val sparseLineStarts: List<Long>
)

private enum class PieceSource {
    ORIGINAL,
    ADDITIONS
}

private data class DocumentPiece(
    val source: PieceSource,
    val start: Long,
    val length: Long
)

/**
 * Disk-backed piece table.
 *
 * Original bytes remain immutable in the original backing store.
 * Inserted bytes are appended to a separate additions store.
 * Logical edits only change the piece list.
 */
class DiskBackedPieceTable internal constructor(
    private val backingStore: DocumentBackingStore,
    private val documents: LocalDocumentUseCases,
    private val reference: LocalDocumentReference,
    private var expectedRevision: LocalDocumentRevision,
    private val originalStoreId: String,
    private val additionsStoreId: String,
    originalLength: Long
) {
    private var pieces = if (originalLength > 0L) {
        mutableListOf(
            DocumentPiece(PieceSource.ORIGINAL, 0L, originalLength)
        )
    } else {
        mutableListOf()
    }

    private var closed = false

    val lengthBytes: Long
        get() = synchronized(this) {
            pieces.sumOf { it.length }
        }

    suspend fun replace(
        startPositionBytes: Long,
        endPositionBytes: Long,
        replacement: String
    ): DocumentEngineResult<Unit> {
        if (closed) return failure("INVALID_SESSION", "Editor đã đóng.")

        val currentLength = lengthBytes
        if (
            startPositionBytes < 0L ||
            endPositionBytes < startPositionBytes ||
            endPositionBytes > currentLength
        ) {
            return failure("INVALID_ARGUMENT", "Vùng thay thế không hợp lệ.")
        }

        if (
            !isUtf8Boundary(startPositionBytes) ||
            !isUtf8Boundary(endPositionBytes)
        ) {
            return failure(
                "INVALID_UTF8_BOUNDARY",
                "Vị trí chỉnh sửa nằm giữa một ký tự UTF-8."
            )
        }

        val inserted = replacement.toByteArray(StandardCharsets.UTF_8)
        val insertedStart = if (inserted.isNotEmpty()) {
            backingStore.append(
                additionsStoreId,
                inserted,
                0,
                inserted.size
            )
        } else {
            0L
        }

        synchronized(this) {
            val prefix = slice(pieces, 0L, startPositionBytes)
            val suffix = slice(
                pieces,
                endPositionBytes,
                currentLength
            )

            val updated = mutableListOf<DocumentPiece>()
            updated.addAll(prefix)

            if (inserted.isNotEmpty()) {
                updated.add(
                    DocumentPiece(
                        PieceSource.ADDITIONS,
                        insertedStart,
                        inserted.size.toLong()
                    )
                )
            }

            updated.addAll(suffix)
            pieces = coalesce(updated)
        }

        return DocumentEngineResult.Success(Unit)
    }

    suspend fun readAt(
        positionBytes: Long,
        maxBytes: Int
    ): DocumentEngineResult<ByteArray> {
        if (closed) return failure("INVALID_SESSION", "Editor đã đóng.")
        if (positionBytes < 0L || maxBytes <= 0) {
            return failure("INVALID_ARGUMENT", "Vị trí hoặc kích thước không hợp lệ.")
        }

        val snapshot = synchronized(this) { pieces.toList() }
        val total = snapshot.sumOf { it.length }

        if (positionBytes >= total) {
            return DocumentEngineResult.Success(ByteArray(0))
        }

        val wanted = minOf(maxBytes.toLong(), total - positionBytes)
        val output = ByteArray(wanted.toInt())

        var logicalCursor = 0L
        var outputCursor = 0

        for (piece in snapshot) {
            val pieceEnd = logicalCursor + piece.length

            if (pieceEnd > positionBytes && outputCursor < output.size) {
                val withinPiece = maxOf(0L, positionBytes - logicalCursor)
                val sourcePosition = piece.start + withinPiece
                val available = piece.length - withinPiece
                val count = minOf(
                    available,
                    (output.size - outputCursor).toLong()
                ).toInt()

                if (count > 0) {
                    val storeId = when (piece.source) {
                        PieceSource.ORIGINAL -> originalStoreId
                        PieceSource.ADDITIONS -> additionsStoreId
                    }

                    val bytes = backingStore.readAt(
                        storeId,
                        sourcePosition,
                        count
                    )

                    if (bytes.size != count) {
                        return failure(
                            "BACKING_STORE_SHORT_READ",
                            "Backing store trả về ít byte hơn yêu cầu."
                        )
                    }

                    bytes.copyInto(output, outputCursor)
                    outputCursor += count
                }
            }

            logicalCursor = pieceEnd
            if (outputCursor >= output.size) break
        }

        return DocumentEngineResult.Success(
            if (outputCursor == output.size) output
            else output.copyOf(outputCursor)
        )
    }

    suspend fun save(): DocumentEngineResult<LocalDocumentWriteCommit> {
        if (closed) return failure("INVALID_SESSION", "Editor đã đóng.")

        val (snapshot, revisionAtStart) = synchronized(this) {
            if (closed) return failure("INVALID_SESSION", "Editor đã đóng.")
            pieces.toList() to expectedRevision
        }
        val begun = documents.beginWrite(reference, revisionAtStart).result

        if (begun !is LocalDocumentResult.Success) {
            return begun.toEngineFailure()
        }

        val writeSessionId = begun.value.sessionId

        try {
            for (piece in snapshot) {
                val storeId = when (piece.source) {
                    PieceSource.ORIGINAL -> originalStoreId
                    PieceSource.ADDITIONS -> additionsStoreId
                }

                var position = piece.start
                var remaining = piece.length

                while (remaining > 0L) {
                    val count = minOf(256L * 1024L, remaining).toInt()
                    val bytes = backingStore.readAt(storeId, position, count)

                    if (bytes.isEmpty()) {
                        documents.abortWrite(writeSessionId)
                        return failure(
                            "BACKING_STORE_SHORT_READ",
                            "Không đọc đủ dữ liệu để lưu."
                        )
                    }

                    var offset = 0
                    while (offset < bytes.size) {
                        val progress = documents.writeChunk(
                            writeSessionId,
                            bytes,
                            offset,
                            bytes.size - offset
                        ).result

                        if (progress !is LocalDocumentResult.Success) {
                            documents.abortWrite(writeSessionId)
                            return progress.toEngineFailure()
                        }

                        val accepted = progress.value.bytesAccepted
                        if (accepted <= 0 || accepted > bytes.size - offset) {
                            documents.abortWrite(writeSessionId)
                            return failure(
                                "INVALID_WRITE_PROGRESS",
                                "Provider trả số byte ghi không hợp lệ."
                            )
                        }

                        offset += accepted
                    }

                    position += bytes.size.toLong()
                    remaining -= bytes.size.toLong()
                }
            }

            return when (
                val committed = documents.commitWrite(writeSessionId).result
            ) {
                is LocalDocumentResult.Success -> {
                    synchronized(this) {
                        expectedRevision = committed.value.revisionAfter
                    }
                    DocumentEngineResult.Success(committed.value)
                }

                is LocalDocumentResult.Failure -> {
                    documents.abortWrite(writeSessionId)
                    committed.toEngineFailure()
                }
            }
        } catch (cancelled: CancellationException) {
            documents.abortWrite(writeSessionId)
            throw cancelled
        } catch (error: Exception) {
            documents.abortWrite(writeSessionId)
            return failure("SAVE_ERROR", error.message)
        }
    }

    suspend fun close() {
        if (closed) return
        closed = true
        backingStore.delete(additionsStoreId)
    }

    private suspend fun isUtf8Boundary(position: Long): Boolean {
        if (position == 0L || position == lengthBytes) return true

        val byte = readAt(position, 1)
        if (byte !is DocumentEngineResult.Success || byte.value.isEmpty()) {
            return false
        }

        val value = byte.value[0].toInt() and 0xFF
        return (value and 0xC0) != 0x80
    }

    private fun slice(
        source: List<DocumentPiece>,
        start: Long,
        end: Long
    ): List<DocumentPiece> {
        if (start >= end) return emptyList()

        val result = mutableListOf<DocumentPiece>()
        var logicalCursor = 0L

        for (piece in source) {
            val pieceEnd = logicalCursor + piece.length
            val overlapStart = maxOf(start, logicalCursor)
            val overlapEnd = minOf(end, pieceEnd)

            if (overlapStart < overlapEnd) {
                val relative = overlapStart - logicalCursor
                result.add(
                    DocumentPiece(
                        source = piece.source,
                        start = piece.start + relative,
                        length = overlapEnd - overlapStart
                    )
                )
            }

            logicalCursor = pieceEnd
            if (logicalCursor >= end) break
        }

        return result
    }

    private fun coalesce(
        source: List<DocumentPiece>
    ): MutableList<DocumentPiece> {
        val result = mutableListOf<DocumentPiece>()

        for (piece in source) {
            if (piece.length <= 0L) continue

            val previous = result.lastOrNull()
            if (
                previous != null &&
                previous.source == piece.source &&
                previous.start + previous.length == piece.start
            ) {
                result[result.lastIndex] = previous.copy(
                    length = previous.length + piece.length
                )
            } else {
                result.add(piece)
            }
        }

        return result
    }

    private fun <T> failure(
        reason: String,
        detail: String? = null
    ): DocumentEngineResult<T> =
        DocumentEngineResult.Failure(reason, detail)
}

private fun <T> LocalDocumentResult<T>.toEngineFailure():
    DocumentEngineResult.Failure =
    when (this) {
        is LocalDocumentResult.Success ->
            DocumentEngineResult.Failure(
                "UNEXPECTED_SUCCESS",
                "Không thể chuyển Success thành Failure."
            )

        is LocalDocumentResult.Failure ->
            DocumentEngineResult.Failure(reason.name, detail)
    }

/**
 * Lazy sequential document cache.
 *
 * The source is consumed in bounded chunks. Bytes are persisted to the
 * backing store, so SAF does not need seek/random access. Filesystem
 * documents also use the same deterministic cache path.
 */
class DiskBackedDocumentEngine(
    private val documents: LocalDocumentUseCases,
    private val backingStore: DocumentBackingStore
) {
    companion object {
        const val CHUNK_BYTES = 256 * 1024
        const val MAX_VIEWPORT_BYTES = 256 * 1024
        const val SPARSE_LINE_STRIDE = 256L
    }

    private class Session(
        val document: EngineDocument,
        val backingStoreId: String
    ) {
        var cachedBytes = 0L
        var eof = false
        var busy = false
        var editor: DiskBackedPieceTable? = null
        var lineCount = 1L
        val sparseLineStarts = mutableListOf(0L)
    }

    private val sessions = ConcurrentHashMap<String, Session>()

    suspend fun open(
        reference: LocalDocumentReference
    ): DocumentEngineResult<EngineDocument> {
        val opened = documents.openRead(reference).result

        if (opened !is LocalDocumentResult.Success) {
            return opened.toEngineFailure()
        }

        val source = opened.value

        return try {
            val storeId = backingStore.create()
            val document = EngineDocument(
                sessionId = source.sessionId,
                reference = reference,
                displayName = source.metadata.displayName,
                mimeType = source.metadata.mimeType,
                sizeBytes = source.metadata.sizeBytes,
                revision = source.revision,
                maxChunkBytes = source.maxChunkBytes
            )

            sessions[source.sessionId] = Session(document, storeId)
            DocumentEngineResult.Success(document)
        } catch (cancelled: CancellationException) {
            documents.closeRead(source.sessionId)
            throw cancelled
        } catch (error: Exception) {
            documents.closeRead(source.sessionId)
            DocumentEngineResult.Failure(
                "BACKING_STORE_CREATE_FAILED",
                error.message
            )
        }
    }

    suspend fun readViewport(
        sessionId: String,
        positionBytes: Long,
        maxBytes: Int
    ): DocumentEngineResult<DocumentViewport> {
        val session = sessions[sessionId]
            ?: return failure("INVALID_SESSION", "Phiên tài liệu không tồn tại.")

        if (positionBytes < 0L || maxBytes <= 0 ||
            maxBytes > MAX_VIEWPORT_BYTES
        ) {
            return failure(
                "INVALID_ARGUMENT",
                "Viewport phải có vị trí không âm và kích thước từ 1 đến 256 KiB."
            )
        }

        if (!enter(session)) {
            return failure("SESSION_BUSY", "Tài liệu đang được xử lý.")
        }

        try {
            val requestedEnd = safeAdd(
                safeAdd(positionBytes, maxBytes.toLong()),
                3L
            )

            ensureCached(session, requestedEnd)

            if (positionBytes >= session.cachedBytes) {
                return DocumentEngineResult.Success(
                    DocumentViewport(
                        text = "",
                        startPositionBytes = session.cachedBytes,
                        endPositionBytes = session.cachedBytes,
                        cachedBytes = session.cachedBytes,
                        sourceSizeBytes = session.document.sizeBytes,
                        endOfDocument = session.eof,
                        indexedLineCount = session.lineCount,
                        sparseLineStarts = session.sparseLineStarts.toList()
                    )
                )
            }

            var safeStart = positionBytes
            while (safeStart > 0L && safeStart < session.cachedBytes) {
                val byte = backingStore.readAt(
                    session.backingStoreId,
                    safeStart,
                    1
                ).firstOrNull()?.toInt()?.and(0xFF) ?: break

                if ((byte and 0xC0) != 0x80) break
                safeStart--
            }

            var safeEnd = minOf(
                safeAdd(positionBytes, maxBytes.toLong()),
                session.cachedBytes
            )

            while (safeEnd < session.cachedBytes) {
                val byte = backingStore.readAt(
                    session.backingStoreId,
                    safeEnd,
                    1
                ).firstOrNull()?.toInt()?.and(0xFF) ?: break

                if ((byte and 0xC0) != 0x80) break
                safeEnd++
            }

            val length = (safeEnd - safeStart).coerceAtLeast(0L)
            val bytes = backingStore.readAt(
                session.backingStoreId,
                safeStart,
                minOf(length, Int.MAX_VALUE.toLong()).toInt()
            )

            return DocumentEngineResult.Success(
                DocumentViewport(
                    text = String(bytes, StandardCharsets.UTF_8),
                    startPositionBytes = safeStart,
                    endPositionBytes = safeStart + bytes.size,
                    cachedBytes = session.cachedBytes,
                    sourceSizeBytes = session.document.sizeBytes,
                    endOfDocument = session.eof &&
                        safeStart + bytes.size >= session.cachedBytes,
                    indexedLineCount = session.lineCount,
                    sparseLineStarts = session.sparseLineStarts.toList()
                )
            )
        } catch (cancelled: CancellationException) {
            throw cancelled
        } catch (error: Exception) {
            return failure("VIEWPORT_READ_FAILED", error.message)
        } finally {
            leave(session)
        }
    }

    suspend fun openEditor(
        sessionId: String
    ): DocumentEngineResult<DiskBackedPieceTable> {
        val session = sessions[sessionId]
            ?: return failure("INVALID_SESSION", "Phiên tài liệu không tồn tại.")

        if (!enter(session)) {
            return failure("SESSION_BUSY", "Tài liệu đang được xử lý.")
        }

        try {
            ensureCached(session, Long.MAX_VALUE)

            if (!session.eof) {
                return failure(
                    "SOURCE_NOT_MATERIALIZED",
                    "Chưa đọc hết tài liệu vào backing store."
                )
            }

            val additionsId = backingStore.create()
            val editor = DiskBackedPieceTable(
                backingStore = backingStore,
                documents = documents,
                reference = session.document.reference,
                expectedRevision = session.document.revision,
                originalStoreId = session.backingStoreId,
                additionsStoreId = additionsId,
                originalLength = session.cachedBytes
            )

            session.editor = editor
            return DocumentEngineResult.Success(editor)
        } catch (cancelled: CancellationException) {
            throw cancelled
        } catch (error: Exception) {
            return failure("EDITOR_OPEN_FAILED", error.message)
        } finally {
            leave(session)
        }
    }

    suspend fun close(sessionId: String): DocumentEngineResult<Unit> {
        val session = sessions[sessionId]
            ?: return failure("INVALID_SESSION", "Phiên tài liệu không tồn tại.")

        if (!enter(session)) {
            return failure("SESSION_BUSY", "Tài liệu đang được xử lý.")
        }

        try {
            val closed = documents.closeRead(sessionId).result
            if (closed !is LocalDocumentResult.Success) {
                return closed.toEngineFailure()
            }

            session.editor?.close()
            backingStore.delete(session.backingStoreId)
            sessions.remove(sessionId)

            return DocumentEngineResult.Success(Unit)
        } catch (cancelled: CancellationException) {
            throw cancelled
        } catch (error: Exception) {
            return failure("DOCUMENT_CLOSE_FAILED", error.message)
        } finally {
            leave(session)
        }
    }

    /**
     * Removes only explicitly supplied, inactive engine stores.
     * No automatic age-based deletion is performed.
     */
    suspend fun cleanupStores(
        preserveStoreIds: Set<String>
    ): DocumentEngineResult<Int> {
        return try {
            val active = sessions.values.map { it.backingStoreId }.toSet()
            val protected = preserveStoreIds + active
            var removed = 0

            for (storeId in backingStore.listStoreIds()) {
                if (storeId !in protected) {
                    backingStore.delete(storeId)
                    removed++
                }
            }

            DocumentEngineResult.Success(removed)
        } catch (cancelled: CancellationException) {
            throw cancelled
        } catch (error: Exception) {
            failure("BACKING_STORE_CLEANUP_FAILED", error.message)
        }
    }

    private suspend fun ensureCached(
        session: Session,
        targetEndExclusive: Long
    ) {
        while (!session.eof && session.cachedBytes < targetEndExclusive) {
            val operation = documents.readNext(
                session.document.sessionId,
                minOf(CHUNK_BYTES, session.document.maxChunkBytes)
            )

            when (val result = operation.result) {
                is LocalDocumentResult.Failure ->
                    throw IllegalStateException(
                        "${result.reason}: ${result.detail.orEmpty()}"
                    )

                is LocalDocumentResult.Success -> {
                    val chunk = result.value

                    if (chunk.startPositionBytes != session.cachedBytes) {
                        throw IllegalStateException(
                            "Chunk offset không liên tục: " +
                                "${chunk.startPositionBytes}, expected " +
                                session.cachedBytes
                        )
                    }

                    if (chunk.bytes.isNotEmpty()) {
                        val start = session.cachedBytes

                        backingStore.append(
                            session.backingStoreId,
                            chunk.bytes,
                            0,
                            chunk.bytes.size
                        )

                        indexNewlines(session, start, chunk.bytes)
                        session.cachedBytes += chunk.bytes.size.toLong()
                    } else if (!chunk.endOfDocument) {
                        throw IllegalStateException(
                            "Provider trả chunk rỗng nhưng chưa báo EOF."
                        )
                    }

                    if (chunk.endOfDocument) {
                        session.eof = true
                    }
                }
            }
        }
    }

    private fun indexNewlines(
        session: Session,
        startPosition: Long,
        bytes: ByteArray
    ) {
        for (index in bytes.indices) {
            if ((bytes[index].toInt() and 0xFF) == 0x0A) {
                session.lineCount++

                if (
                    (session.lineCount - 1L) % SPARSE_LINE_STRIDE == 0L
                ) {
                    session.sparseLineStarts.add(
                        startPosition + index + 1L
                    )
                }
            }
        }
    }

    private fun enter(session: Session): Boolean =
        synchronized(session) {
            if (session.busy) {
                false
            } else {
                session.busy = true
                true
            }
        }

    private fun leave(session: Session) {
        synchronized(session) {
            session.busy = false
        }
    }

    private fun safeAdd(left: Long, right: Long): Long =
        if (Long.MAX_VALUE - left < right) Long.MAX_VALUE
        else left + right

    private fun <T> failure(
        reason: String,
        detail: String? = null
    ): DocumentEngineResult<T> =
        DocumentEngineResult.Failure(reason, detail)
}
