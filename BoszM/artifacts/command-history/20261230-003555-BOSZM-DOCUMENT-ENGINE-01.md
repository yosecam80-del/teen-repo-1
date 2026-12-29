# CTRL-1 | 20261230-003555-BOSZM-DOCUMENT-ENGINE-01

- Timestamp: 2026-12-30T00:36:21+07:00.
- Objective: implement the approved disk-backed Document Engine slice.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: 118f74dff2659a45d372191c32bd98774c287438.
- Continues: 20261229-170052-BOSZM-LARGE-TEXT-DESIGN-01.
- Previous CTRL-1: artifacts/command-history/20261230-000430-BOSZM-LOCAL-FILES-UI-RESTORE-FIX-01.md.
- Approved scope: Application backing-store contract, disk-backed engine, Android backing-store adapter, App composition, Progress, build and CTRL-1 history.
- Files touched:
  - android/core/application/src/main/kotlin/com/boszm/core/application/document/DocumentBackingStore.kt
  - android/core/application/src/main/kotlin/com/boszm/core/application/document/DiskBackedDocumentEngine.kt
  - android/app/src/main/java/com/boszm/app/storage/AndroidDocumentBackingStore.kt
  - android/app/src/main/java/com/boszm/app/BoszMAppContainer.kt
  - Progress.md
  - artifacts/command-history/20261230-003555-BOSZM-DOCUMENT-ENGINE-01.md
- Dependencies: unchanged.
- Domain contract and AndroidLocalDocumentAdapter: unchanged.
- Build result: FAIL.
- Build exit: 1.
- Build output: /data/data/com.termux/files/home/None/tmp/BoszM/20261230-003555-BOSZM-DOCUMENT-ENGINE-01/build-runner-output.log.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261230-003555-BOSZM-DOCUMENT-ENGINE-01.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261230-003555-BOSZM-DOCUMENT-ENGINE-01.
- Runtime behavior: NOT VERIFIED.
- State: GENERATED until Bosz returns execution output.

## Exact command payload

shopt -s expand_aliases
unset BASH_ENV
if [ -n "${WW_LIVE_ENV:-}" ] && [ -r "$WW_LIVE_ENV" ]; then
	source "$WW_LIVE_ENV"
else
	if [ -f "/data/data/com.termux/files/home/WWW/config/dump/aliases" ]; then source "/data/data/com.termux/files/home/WWW/config/dump/aliases"; elif [ -f "$HOME/.bash_aliases" ]; then source "$HOME/.bash_aliases"; fi
	if [ -f "/data/data/com.termux/files/home/WWW/config/dump/functions" ]; then source "/data/data/com.termux/files/home/WWW/config/dump/functions"; elif [ -f "$HOME/.bash_functions" ]; then source "$HOME/.bash_functions"; fi
fi
ẃ() { WW_ROOT="/data/data/com.termux/files/home/WWW" command "/data/data/com.termux/files/home/WWW/bin/ww-bin" "$@"; }
termux-clipboard-get() {
	if [ -n "${WW_FAKE_CLIP:-}" ] && [ -f "$WW_FAKE_CLIP" ]; then
		cat "$WW_FAKE_CLIP"
	else
		command termux-clipboard-get "$@"
	fi
}
termux-clipboard-set() {
	if [ -n "${WW_FAKE_CLIP:-}" ]; then
		cat > "$WW_FAKE_CLIP"
	else
		command termux-clipboard-set "$@"
	fi
}
# Xtrace (default OFF, WW_XTRACE=1 on)
if [ "${WW_XTRACE:-0}" = "1" ]; then
  exec 10>"$WW_XTRACE_LOG" 2>/dev/null
  export BASH_XTRACEFD=10
  export PS4='__WWXT__ L${LINENO}: '
  set -x
fi
# DEBUG trap (default ON, WW_DEBUG_TRAP=0 off)
if [ "${WW_DEBUG_TRAP:-1}" != "0" ]; then
  __ww_trap() { if [ -n "${__WW_IN_TRAP:-}" ]; then return; fi; __WW_IN_TRAP=1; printf '%s\n' "$BASH_COMMAND" >> "$WW_TRAP_LOG"; unset __WW_IN_TRAP; }
  trap '__ww_trap' DEBUG
fi
# __WW_CONTENT_START__
#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

# ============================================================
# SETUP
# ============================================================

GIT_ROOT="$(git -C "$HOME/teen-repo-1" rev-parse --show-toplevel)"
SOURCE_ROOT="$(realpath "$GIT_ROOT/BoszM")"
ANDROID_ROOT="$(realpath "$SOURCE_ROOT/android")"

APP_ROOT="$SOURCE_ROOT/android/app/src/main/java/com/boszm/app"
APP_STORAGE="$APP_ROOT/storage"
APP_DOC="$APP_ROOT/document"

APPLICATION_ROOT="$SOURCE_ROOT/android/core/application/src/main/kotlin/com/boszm/core/application"
APPLICATION_DOC="$APPLICATION_ROOT/document"

PROGRESS_FILE="$SOURCE_ROOT/Progress.md"
HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"

CLOUD_BASELINE="118f74dff2659a45d372191c32bd98774c287438"
CONTINUES="20261229-170052-BOSZM-LARGE-TEXT-DESIGN-01"
PREVIOUS_HISTORY="20261230-000430-BOSZM-LOCAL-FILES-UI-RESTORE-FIX-01.md"

SESSION_ID="$(date +%Y%m%d-%H%M%S)-BOSZM-DOCUMENT-ENGINE-01"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION_ID"
BACKUP_ROOT="$HOME/None/backup/BoszM/$SESSION_ID"

HISTORY_FILE="$HISTORY_DIR/$SESSION_ID.md"
BUILD_LOG="$TMP_ROOT/build-runner-output.log"

mkdir -p "$TMP_ROOT" "$BACKUP_ROOT" "$HISTORY_DIR"
mkdir -p "$APPLICATION_DOC" "$APP_STORAGE" "$APP_DOC"

SCRIPT_PATH="${BASH_SOURCE[0]:-}"
if [ -n "$SCRIPT_PATH" ] && [ -f "$SCRIPT_PATH" ]; then
    cp -p "$SCRIPT_PATH" "$TMP_ROOT/command-payload.sh"
fi

cp -p "$PROGRESS_FILE" "$BACKUP_ROOT/Progress.md"
cp -p "$APP_ROOT/BoszMAppContainer.kt" "$BACKUP_ROOT/BoszMAppContainer.kt"

printf 'SESSION_ID=%s\n' "$SESSION_ID"
printf 'GIT_ROOT=%s\n' "$GIT_ROOT"
printf 'SOURCE_ROOT=%s\n' "$SOURCE_ROOT"
printf 'ANDROID_ROOT=%s\n' "$ANDROID_ROOT"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"
printf 'BACKUP_ROOT=%s\n' "$BACKUP_ROOT"

# ============================================================
# MUTATE
# ============================================================

write_atomic() {
    local target="$1"
    local content_file="$2"
    local temp_file

    temp_file="$(mktemp "$(dirname "$target")/.$(basename "$target").$SESSION_ID.XXXXXX")"
    cat "$content_file" > "$temp_file"
    mv -f "$temp_file" "$target"
}

cat > "$TMP_ROOT/DocumentBackingStore.kt" <<'KOTLIN'
package com.boszm.core.application.document

/**
 * Application-owned backing store contract.
 * Implementation belongs to Infrastructure, not Domain.
 *
 * All offsets and lengths are byte-based.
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
KOTLIN

cat > "$TMP_ROOT/DiskBackedDocumentEngine.kt" <<'KOTLIN'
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
    private val expectedRevision: LocalDocumentRevision,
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

        val snapshot = synchronized(this) { pieces.toList() }
        val begun = documents.beginWrite(reference, expectedRevision).result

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
                is LocalDocumentResult.Success ->
                    DocumentEngineResult.Success(committed.value)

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
            failure("VIEWPORT_READ_FAILED", error.message)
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
            failure("EDITOR_OPEN_FAILED", error.message)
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
            failure("DOCUMENT_CLOSE_FAILED", error.message)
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
KOTLIN

cat > "$TMP_ROOT/AndroidDocumentBackingStore.kt" <<'KOTLIN'
package com.boszm.app.storage

import android.content.Context
import com.boszm.core.application.document.DocumentBackingStore
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.io.File
import java.io.RandomAccessFile
import java.util.UUID

/**
 * App-private persistent backing store.
 *
 * Files are owned by BoszM. The caller receives opaque UUIDs, never paths.
 * No source document is modified by this store.
 */
class AndroidDocumentBackingStore(context: Context) : DocumentBackingStore {

    private val root = File(
        context.applicationContext.filesDir,
        "document-engine"
    )

    private fun resolve(storeId: String): File {
        require(
            storeId.matches(
                Regex("^[0-9a-fA-F-]{36}$")
            )
        ) {
            "Backing store ID không hợp lệ."
        }

        val canonicalRoot = root.canonicalFile
        val file = File(canonicalRoot, "$storeId.bin").canonicalFile

        require(file.parentFile == canonicalRoot) {
            "Backing store path nằm ngoài vùng lưu trữ."
        }

        return file
    }

    override suspend fun create(): String = withContext(Dispatchers.IO) {
        if (!root.exists() && !root.mkdirs()) {
            throw IllegalStateException(
                "Không tạo được thư mục backing store."
            )
        }

        val id = UUID.randomUUID().toString()
        val file = resolve(id)

        if (!file.createNewFile()) {
            throw IllegalStateException(
                "Không tạo được backing store mới."
            )
        }

        id
    }

    override suspend fun append(
        storeId: String,
        bytes: ByteArray,
        offset: Int,
        length: Int
    ): Long = withContext(Dispatchers.IO) {
        require(offset >= 0 && length > 0)
        require(offset <= bytes.size && length <= bytes.size - offset)

        val file = resolve(storeId)
        require(file.isFile) { "Backing store không tồn tại." }

        RandomAccessFile(file, "rw").use { output ->
            output.seek(output.length())
            output.write(bytes, offset, length)
            output.fd.sync()
            output.length()
        }
    }

    override suspend fun readAt(
        storeId: String,
        positionBytes: Long,
        maxBytes: Int
    ): ByteArray = withContext(Dispatchers.IO) {
        require(positionBytes >= 0L && maxBytes > 0)

        val file = resolve(storeId)
        require(file.isFile) { "Backing store không tồn tại." }

        RandomAccessFile(file, "r").use { input ->
            if (positionBytes >= input.length()) {
                return@use ByteArray(0)
            }

            input.seek(positionBytes)
            val count = minOf(
                maxBytes.toLong(),
                input.length() - positionBytes
            ).toInt()

            val bytes = ByteArray(count)
            input.readFully(bytes)
            bytes
        }
    }

    override suspend fun length(storeId: String): Long =
        withContext(Dispatchers.IO) {
            val file = resolve(storeId)
            require(file.isFile) { "Backing store không tồn tại." }
            file.length()
        }

    override suspend fun delete(storeId: String) =
        withContext(Dispatchers.IO) {
            val file = resolve(storeId)
            if (file.exists() && !file.delete()) {
                throw IllegalStateException(
                    "Không xóa được backing store."
                )
            }
            Unit
        }

    override suspend fun listStoreIds(): List<String> =
        withContext(Dispatchers.IO) {
            if (!root.isDirectory) return@withContext emptyList()

            root.listFiles()
                ?.asSequence()
                ?.filter {
                    it.isFile &&
                        it.name.matches(
                            Regex("^[0-9a-fA-F-]{36}\\.bin$")
                        )
                }
                ?.map { it.name.removeSuffix(".bin") }
                ?.toList()
                ?: emptyList()
        }
}
KOTLIN

write_atomic \
    "$APPLICATION_DOC/DocumentBackingStore.kt" \
    "$TMP_ROOT/DocumentBackingStore.kt"

write_atomic \
    "$APPLICATION_DOC/DiskBackedDocumentEngine.kt" \
    "$TMP_ROOT/DiskBackedDocumentEngine.kt"

write_atomic \
    "$APP_STORAGE/AndroidDocumentBackingStore.kt" \
    "$TMP_ROOT/AndroidDocumentBackingStore.kt"

cat > "$TMP_ROOT/BoszMAppContainer.kt" <<'KOTLIN'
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
KOTLIN

write_atomic \
    "$APP_ROOT/BoszMAppContainer.kt" \
    "$TMP_ROOT/BoszMAppContainer.kt"

BUILD_RESULT="FAIL"
BUILD_EXIT=125

if bash "$SOURCE_ROOT/tools/BoszMbuild" \
    --project "$ANDROID_ROOT" \
    > "$BUILD_LOG" 2>&1; then
    BUILD_RESULT="PASS"
    BUILD_EXIT=0
else
    BUILD_EXIT=$?
fi

UPDATED_AT="$(date -Iseconds)"

PROGRESS_TMP="$(mktemp "$SOURCE_ROOT/.Progress.md.$SESSION_ID.XXXXXX")"
cat "$PROGRESS_FILE" > "$PROGRESS_TMP"

cat >> "$PROGRESS_TMP" <<PROGRESS_ENTRY

## $SESSION_ID - Disk-backed Document Engine

- Approval: Bosz duyệt bắt đầu Lát 3.
- Cloud baseline: $CLOUD_BASELINE.
- Continues: $CONTINUES.
- Previous CTRL-1: artifacts/command-history/$PREVIOUS_HISTORY.
- Scope: Application Document Engine, backing-store contract, Android private backing-store adapter và App composition.
- Added: android/core/application/src/main/kotlin/com/boszm/core/application/document/DocumentBackingStore.kt.
- Added: android/core/application/src/main/kotlin/com/boszm/core/application/document/DiskBackedDocumentEngine.kt.
- Added: android/app/src/main/java/com/boszm/app/storage/AndroidDocumentBackingStore.kt.
- Updated: android/app/src/main/java/com/boszm/app/BoszMAppContainer.kt.
- Reader cache: sequential 256 KiB chunks, lazy materialization tới viewport; không giới hạn tổng dung lượng.
- SAF: chỉ dùng readNext; không giả định seek hoặc random access.
- UTF-8: viewport điều chỉnh byte boundary; line index dùng sparse offset theo stride 256.
- Editor model: original store bất biến, additions store riêng, piece-table chỉnh sửa theo byte offset.
- Save path: sequential chunk writes qua LocalDocumentUseCases và expected revision; provider failure được giữ nguyên.
- Backing store: app-private persistent files; ID opaque; cleanup chỉ xóa store được chỉ định, không tự dọn theo tuổi.
- Domain, LocalDocumentPort, AndroidLocalDocumentAdapter, UI và dependencies: unchanged.
- Reader/Editor UI: NOT IMPLEMENTED.
- Session recovery sau process death: NOT IMPLEMENTED; engine sessions hiện nằm trong memory.
- SAF write: vẫn UNSUPPORTED theo adapter hiện tại.
- Build command: bash BoszM/tools/BoszMbuild --project android/.
- Build result: $BUILD_RESULT.
- Build exit: $BUILD_EXIT.
- Build output: $BUILD_LOG.
- Backup: $BACKUP_ROOT.
- Temporary output: $TMP_ROOT.
- CTRL-1 history: artifacts/command-history/$SESSION_ID.md.
- Runtime large-file behavior: NOT VERIFIED.
- Updated: $UPDATED_AT.
PROGRESS_ENTRY

mv -f "$PROGRESS_TMP" "$PROGRESS_FILE"

HISTORY_TMP="$(mktemp "$HISTORY_DIR/.$SESSION_ID.XXXXXX")"

{
    cat <<HISTORY_HEADER
# CTRL-1 | $SESSION_ID

- Timestamp: $UPDATED_AT.
- Objective: implement the approved disk-backed Document Engine slice.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: $CLOUD_BASELINE.
- Continues: $CONTINUES.
- Previous CTRL-1: artifacts/command-history/$PREVIOUS_HISTORY.
- Approved scope: Application backing-store contract, disk-backed engine, Android backing-store adapter, App composition, Progress, build and CTRL-1 history.
- Files touched:
  - android/core/application/src/main/kotlin/com/boszm/core/application/document/DocumentBackingStore.kt
  - android/core/application/src/main/kotlin/com/boszm/core/application/document/DiskBackedDocumentEngine.kt
  - android/app/src/main/java/com/boszm/app/storage/AndroidDocumentBackingStore.kt
  - android/app/src/main/java/com/boszm/app/BoszMAppContainer.kt
  - Progress.md
  - artifacts/command-history/$SESSION_ID.md
- Dependencies: unchanged.
- Domain contract and AndroidLocalDocumentAdapter: unchanged.
- Build result: $BUILD_RESULT.
- Build exit: $BUILD_EXIT.
- Build output: $BUILD_LOG.
- Backup: $BACKUP_ROOT.
- Temporary output: $TMP_ROOT.
- Runtime behavior: NOT VERIFIED.
- State: GENERATED until Bosz returns execution output.

## Exact command payload

HISTORY_HEADER

    if [ -f "$TMP_ROOT/command-payload.sh" ]; then
        cat "$TMP_ROOT/command-payload.sh"
    else
        printf '%s\n' 'Command payload file was not exposed by the execution runner.'
    fi
} > "$HISTORY_TMP"

mv -f "$HISTORY_TMP" "$HISTORY_FILE"

# ============================================================
# REPORT
# ============================================================

printf '\n===== REPORT: STATION RESULTS =====\n'
printf 'SETUP=PASS\n'
printf 'MUTATE_DOCUMENT_BACKING_STORE=PASS\n'
printf 'MUTATE_DOCUMENT_ENGINE=PASS\n'
printf 'MUTATE_ANDROID_BACKING_STORE=PASS\n'
printf 'MUTATE_APP_COMPOSITION=PASS\n'
printf 'MUTATE_PROGRESS=PASS\n'
printf 'MUTATE_HISTORY=PASS\n'
printf 'BUILD_RESULT=%s\n' "$BUILD_RESULT"
printf 'BUILD_EXIT=%s\n' "$BUILD_EXIT"

printf '\n===== REPORT: FILES TOUCHED =====\n'
printf '%s\n' \
    "$APPLICATION_DOC/DocumentBackingStore.kt" \
    "$APPLICATION_DOC/DiskBackedDocumentEngine.kt" \
    "$APP_STORAGE/AndroidDocumentBackingStore.kt" \
    "$APP_ROOT/BoszMAppContainer.kt" \
    "$PROGRESS_FILE" \
    "$HISTORY_FILE"

printf '\n===== REPORT: BACKUP =====\n'
printf '%s\n' "$BACKUP_ROOT"

printf '\n===== REPORT: BUILD OUTPUT =====\n'
tail -n 70 "$BUILD_LOG" || true

printf '\n===== REPORT: SHA256 =====\n'
sha256sum \
    "$APPLICATION_DOC/DocumentBackingStore.kt" \
    "$APPLICATION_DOC/DiskBackedDocumentEngine.kt" \
    "$APP_STORAGE/AndroidDocumentBackingStore.kt" \
    "$APP_ROOT/BoszMAppContainer.kt" \
    "$PROGRESS_FILE" \
    "$HISTORY_FILE"

printf '\n===== REPORT: GIT STATUS =====\n'
git -C "$GIT_ROOT" status -s

printf '\n===== REPORT: DIFF STAT =====\n'
git -C "$GIT_ROOT" diff HEAD --stat

printf '\n===== FINAL RESULT =====\n'
printf 'SESSION_ID=%s\n' "$SESSION_ID"
printf 'BUILD_RESULT=%s\n' "$BUILD_RESULT"
printf 'BUILD_EXIT=%s\n' "$BUILD_EXIT"
printf 'HISTORY=%s\n' "$HISTORY_FILE"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"
printf 'BACKUP_ROOT=%s\n' "$BACKUP_ROOT"

exit "$BUILD_EXIT"
__ww_rc=$?
# Cleanup trace/trap
set +x 2>/dev/null || true
exec 10>&- 2>/dev/null || true
trap - DEBUG 2>/dev/null || true
exit "$__ww_rc"
