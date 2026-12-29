# CTRL-1 | 20261229-225645-BOSZM-LOCAL-DOCUMENT-ADAPTER-01

- Timestamp: 2026-12-29T22:57:11+07:00.
- Objective: implement LOCAL LocalDocumentPort provider adapter.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: 87190d4d94d89a6545f84b7578a5c9034d85e953.
- Continues: 20261229-170052-BOSZM-LARGE-TEXT-DESIGN-01.md.
- Approved scope: LOCAL document adapters, Progress update, APK build and CTRL-1 history.
- Files touched:
  - android/app/src/main/java/com/boszm/app/storage/AndroidLocalDocumentAdapter.kt
  - Progress.md
  - artifacts/command-history/20261229-225645-BOSZM-LOCAL-DOCUMENT-ADAPTER-01.md
- Provider IDs:
  - LOCAL/local.filesystem
  - LOCAL/local.saf
- Filesystem: positional read, sequential read, weak revision, staged write and same-directory atomic rename.
- SAF: sequential read only; random access and generic safe write return UNSUPPORTED.
- No Domain/Application/UI/dependency modifications.
- Build command: bash BoszM/tools/BoszMbuild --project android/.
- Build result observed by command: FAIL.
- Build exit: 1.
- Build output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-225645-BOSZM-LOCAL-DOCUMENT-ADAPTER-01/build-runner-output.log.
- Backup: NOT_REQUIRED.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-225645-BOSZM-LOCAL-DOCUMENT-ADAPTER-01.
- Runtime verification: NOT VERIFIED.
- State: GENERATED until Bosz returns execution output.

## Exact executed payload

```bash
#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

# ============================================================
# SETUP
# ============================================================

GIT_ROOT="$(git -C "$HOME/teen-repo-1" rev-parse --show-toplevel)"
SOURCE_ROOT="$(realpath "$GIT_ROOT/BoszM")"
ANDROID_ROOT="$(realpath "$SOURCE_ROOT/android")"

SESSION_ID="$(date +%Y%m%d-%H%M%S)-BOSZM-LOCAL-DOCUMENT-ADAPTER-01"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION_ID"
BACKUP_ROOT="$HOME/None/backup/BoszM/$SESSION_ID"

STORAGE_DIR="$SOURCE_ROOT/android/app/src/main/java/com/boszm/app/storage"
SOURCE_FILE="$STORAGE_DIR/AndroidLocalDocumentAdapter.kt"
PROGRESS_FILE="$SOURCE_ROOT/Progress.md"
HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"
HISTORY_FILE="$HISTORY_DIR/$SESSION_ID.md"

SOURCE_REL="BoszM/android/app/src/main/java/com/boszm/app/storage/AndroidLocalDocumentAdapter.kt"
PROGRESS_REL="BoszM/Progress.md"

mkdir -p "$TMP_ROOT" "$STORAGE_DIR" "$HISTORY_DIR"

SOURCE_TMP=""
PROGRESS_TMP=""
HISTORY_TMP=""
BACKUP_RESULT="NOT_REQUIRED"

if [ -e "$SOURCE_FILE" ]; then
    mkdir -p "$BACKUP_ROOT"
    cp -p "$SOURCE_FILE" "$BACKUP_ROOT/AndroidLocalDocumentAdapter.kt"
    BACKUP_RESULT="$BACKUP_ROOT/AndroidLocalDocumentAdapter.kt"
fi

if [ -n "$(git -C "$GIT_ROOT" status --short -- "$PROGRESS_REL")" ]; then
    mkdir -p "$BACKUP_ROOT"
    cp -p "$PROGRESS_FILE" "$BACKUP_ROOT/Progress.md"
    BACKUP_RESULT="$BACKUP_ROOT"
fi

printf 'SESSION_ID=%s\n' "$SESSION_ID"
printf 'GIT_ROOT=%s\n' "$GIT_ROOT"
printf 'SOURCE_ROOT=%s\n' "$SOURCE_ROOT"
printf 'ANDROID_ROOT=%s\n' "$ANDROID_ROOT"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"
printf 'BACKUP=%s\n' "$BACKUP_RESULT"

# ============================================================
# MUTATE
# ============================================================

SOURCE_TMP="$(mktemp "$STORAGE_DIR/.AndroidLocalDocumentAdapter.kt.XXXXXX")"

cat > "$SOURCE_TMP" <<'KOTLIN_SOURCE'
package com.boszm.app.storage

import android.content.Context
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.provider.DocumentsContract
import android.system.Os
import android.system.OsConstants
import com.boszm.core.domain.storage.LocalDocumentCapability
import com.boszm.core.domain.storage.LocalDocumentFailure
import com.boszm.core.domain.storage.LocalDocumentMetadata
import com.boszm.core.domain.storage.LocalDocumentPort
import com.boszm.core.domain.storage.LocalDocumentReadChunk
import com.boszm.core.domain.storage.LocalDocumentReadSession
import com.boszm.core.domain.storage.LocalDocumentReference
import com.boszm.core.domain.storage.LocalDocumentResult
import com.boszm.core.domain.storage.LocalDocumentRevision
import com.boszm.core.domain.storage.LocalDocumentWriteCommit
import com.boszm.core.domain.storage.LocalDocumentWriteProgress
import com.boszm.core.domain.storage.LocalDocumentWriteSession
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.io.File
import java.io.FileInputStream
import java.io.FileOutputStream
import java.io.FileNotFoundException
import java.io.IOException
import java.io.InputStream
import java.io.RandomAccessFile
import java.net.URLConnection
import java.security.MessageDigest
import java.util.UUID
import java.util.concurrent.ConcurrentHashMap
import kotlin.coroutines.cancellation.CancellationException

/**
 * LOCAL document adapter.
 *
 * Provider identity:
 * - local.filesystem: file:// locator.
 * - local.saf: content:// document URI thuộc cây SAF đang được cấp quyền.
 *
 * SAF chỉ hỗ trợ đọc tuần tự trong adapter tổng quát này.
 * Không suy diễn write/atomic replace từ FLAG_SUPPORTS_WRITE.
 */
class AndroidLocalDocumentAdapter(context: Context) : LocalDocumentPort {

    companion object {
        const val DOMAIN_ID = "LOCAL"
        const val PROVIDER_FILESYSTEM = "local.filesystem"
        const val PROVIDER_SAF = "local.saf"

        private const val MAX_CHUNK_BYTES = 256 * 1024
        private const val KEY_TREE_URI = "selected_tree_uri"
        private const val PREFERENCES_NAME = "boszm_local_storage"

        private val SAF_PROJECTION = arrayOf(
            DocumentsContract.Document.COLUMN_DISPLAY_NAME,
            DocumentsContract.Document.COLUMN_MIME_TYPE,
            DocumentsContract.Document.COLUMN_SIZE,
            DocumentsContract.Document.COLUMN_LAST_MODIFIED
        )
    }

    private val appContext = context.applicationContext
    private val resolver = appContext.contentResolver
    private val preferences = appContext.getSharedPreferences(
        PREFERENCES_NAME,
        Context.MODE_PRIVATE
    )

    private sealed interface ReadState {
        val reference: LocalDocumentReference
        val metadata: LocalDocumentMetadata
        val revision: LocalDocumentRevision
    }

    private class FilesystemReadState(
        override val reference: LocalDocumentReference,
        override val metadata: LocalDocumentMetadata,
        override val revision: LocalDocumentRevision,
        val file: File,
        val reader: RandomAccessFile
    ) : ReadState

    private class SafReadState(
        override val reference: LocalDocumentReference,
        override val metadata: LocalDocumentMetadata,
        override val revision: LocalDocumentRevision,
        val documentUri: Uri,
        val stream: InputStream,
        var cursor: Long = 0L
    ) : ReadState

    private class FilesystemWriteState(
        val reference: LocalDocumentReference,
        val target: File,
        val staging: File,
        val output: FileOutputStream,
        val expectedRevision: LocalDocumentRevision,
        val digest: MessageDigest,
        var bytesWritten: Long = 0L
    )

    private data class SafInfo(
        val treeUri: Uri,
        val documentUri: Uri,
        val displayName: String,
        val mimeType: String?,
        val sizeBytes: Long?,
        val modifiedMillis: Long?
    )

    private class DocumentProblem(
        val reason: LocalDocumentFailure,
        detail: String
    ) : Exception(detail)

    private val readSessions =
        ConcurrentHashMap<String, ReadState>()

    private val writeSessions =
        ConcurrentHashMap<String, FilesystemWriteState>()

    override suspend fun openRead(
        reference: LocalDocumentReference
    ): LocalDocumentResult<LocalDocumentReadSession> = onIo {
        validateReference(reference)

        when (reference.providerId) {
            PROVIDER_FILESYSTEM -> {
                val file = resolveFilesystemFile(reference)
                val metadata = filesystemMetadata(file)
                val revision = filesystemRevision(file)
                val reader = RandomAccessFile(file, "r")
                val sessionId = UUID.randomUUID().toString()

                readSessions[sessionId] = FilesystemReadState(
                    reference = reference,
                    metadata = metadata,
                    revision = revision,
                    file = file,
                    reader = reader
                )

                LocalDocumentResult.Success(
                    LocalDocumentReadSession(
                        sessionId = sessionId,
                        metadata = metadata,
                        revision = revision,
                        maxChunkBytes = MAX_CHUNK_BYTES
                    )
                )
            }

            PROVIDER_SAF -> {
                val info = querySafInfo(reference.resourceLocator)
                val metadata = safMetadata(info)
                val revision = safRevision(info)
                val stream = resolver.openInputStream(info.documentUri)
                    ?: throw DocumentProblem(
                        LocalDocumentFailure.PROVIDER_UNAVAILABLE,
                        "Provider không mở được luồng đọc."
                    )

                val sessionId = UUID.randomUUID().toString()

                readSessions[sessionId] = SafReadState(
                    reference = reference,
                    metadata = metadata,
                    revision = revision,
                    documentUri = info.documentUri,
                    stream = stream
                )

                LocalDocumentResult.Success(
                    LocalDocumentReadSession(
                        sessionId = sessionId,
                        metadata = metadata,
                        revision = revision,
                        maxChunkBytes = MAX_CHUNK_BYTES
                    )
                )
            }

            else -> throw DocumentProblem(
                LocalDocumentFailure.UNSUPPORTED,
                "LOCAL provider chưa được hỗ trợ."
            )
        }
    }

    override suspend fun readNext(
        sessionId: String,
        maxBytes: Int
    ): LocalDocumentResult<LocalDocumentReadChunk> = onIo {
        validateChunkSize(maxBytes)

        val state = readSessions[sessionId]
            ?: throw DocumentProblem(
                LocalDocumentFailure.INVALID_SESSION,
                "Phiên đọc không tồn tại."
            )

        synchronized(state) {
            when (state) {
                is FilesystemReadState -> {
                    val currentFile =
                        resolveFilesystemFile(state.reference)

                    if (filesystemRevision(currentFile) != state.revision) {
                        throw DocumentProblem(
                            LocalDocumentFailure.SOURCE_CHANGED,
                            "Tệp nguồn đã thay đổi trong phiên đọc."
                        )
                    }

                    val start = state.reader.filePointer
                    val buffer = ByteArray(maxBytes)
                    val count = state.reader.read(buffer)
                    val bytes = if (count > 0) {
                        buffer.copyOf(count)
                    } else {
                        ByteArray(0)
                    }

                    LocalDocumentResult.Success(
                        LocalDocumentReadChunk(
                            bytes = bytes,
                            startPositionBytes = start,
                            endOfDocument = count < 0 ||
                                state.reader.filePointer >= currentFile.length()
                        )
                    )
                }

                is SafReadState -> {
                    val currentInfo =
                        querySafInfo(state.reference.resourceLocator)

                    if (safRevision(currentInfo) != state.revision) {
                        throw DocumentProblem(
                            LocalDocumentFailure.SOURCE_CHANGED,
                            "Tệp SAF đã thay đổi trong phiên đọc."
                        )
                    }

                    val buffer = ByteArray(maxBytes)
                    var count: Int

                    do {
                        count = state.stream.read(buffer)
                    } while (count == 0)

                    val start = state.cursor
                    val bytes = if (count > 0) {
                        buffer.copyOf(count)
                    } else {
                        ByteArray(0)
                    }

                    if (count > 0) {
                        state.cursor += count.toLong()
                    }

                    LocalDocumentResult.Success(
                        LocalDocumentReadChunk(
                            bytes = bytes,
                            startPositionBytes = start,
                            endOfDocument = count < 0
                        )
                    )
                }
            }
        }
    }

    override suspend fun readAt(
        sessionId: String,
        positionBytes: Long,
        maxBytes: Int
    ): LocalDocumentResult<LocalDocumentReadChunk> = onIo {
        if (positionBytes < 0L) {
            throw DocumentProblem(
                LocalDocumentFailure.INVALID_ARGUMENT,
                "Vị trí đọc không được âm."
            )
        }

        validateChunkSize(maxBytes)

        val state = readSessions[sessionId]
            ?: throw DocumentProblem(
                LocalDocumentFailure.INVALID_SESSION,
                "Phiên đọc không tồn tại."
            )

        synchronized(state) {
            when (state) {
                is FilesystemReadState -> {
                    val currentFile =
                        resolveFilesystemFile(state.reference)

                    if (filesystemRevision(currentFile) != state.revision) {
                        throw DocumentProblem(
                            LocalDocumentFailure.SOURCE_CHANGED,
                            "Tệp nguồn đã thay đổi trong phiên đọc."
                        )
                    }

                    val previousPosition = state.reader.filePointer

                    try {
                        state.reader.seek(positionBytes)

                        val buffer = ByteArray(maxBytes)
                        val count = state.reader.read(buffer)
                        val bytes = if (count > 0) {
                            buffer.copyOf(count)
                        } else {
                            ByteArray(0)
                        }

                        LocalDocumentResult.Success(
                            LocalDocumentReadChunk(
                                bytes = bytes,
                                startPositionBytes = positionBytes,
                                endOfDocument = count < 0 ||
                                    state.reader.filePointer >= currentFile.length()
                            )
                        )
                    } finally {
                        state.reader.seek(previousPosition)
                    }
                }

                is SafReadState -> LocalDocumentResult.Failure(
                    LocalDocumentFailure.UNSUPPORTED,
                    "SAF provider tổng quát không bảo đảm đọc theo vị trí."
                )
            }
        }
    }

    override suspend fun closeRead(
        sessionId: String
    ): LocalDocumentResult<Unit> = onIo {
        val state = readSessions.remove(sessionId)
            ?: throw DocumentProblem(
                LocalDocumentFailure.INVALID_SESSION,
                "Phiên đọc không tồn tại."
            )

        synchronized(state) {
            when (state) {
                is FilesystemReadState -> state.reader.close()
                is SafReadState -> state.stream.close()
            }
        }

        LocalDocumentResult.Success(Unit)
    }

    override suspend fun beginWrite(
        reference: LocalDocumentReference,
        expectedRevision: LocalDocumentRevision
    ): LocalDocumentResult<LocalDocumentWriteSession> = onIo {
        validateReference(reference)

        if (reference.providerId == PROVIDER_SAF) {
            return@onIo LocalDocumentResult.Failure(
                LocalDocumentFailure.UNSUPPORTED,
                "SAF provider tổng quát chưa chứng minh được staging và thay thế an toàn. Tệp gốc được giữ nguyên."
            )
        }

        if (reference.providerId != PROVIDER_FILESYSTEM) {
            throw DocumentProblem(
                LocalDocumentFailure.UNSUPPORTED,
                "Provider không hỗ trợ ghi."
            )
        }

        val target = resolveFilesystemFile(reference)
        val parent = target.parentFile
            ?: throw DocumentProblem(
                LocalDocumentFailure.INVALID_REFERENCE,
                "Không xác định được thư mục cha."
            )

        if (!target.canWrite() || !parent.canWrite()) {
            throw DocumentProblem(
                LocalDocumentFailure.ACCESS_DENIED,
                "Không có quyền ghi tệp hoặc thay thế trong thư mục."
            )
        }

        val currentRevision = filesystemRevision(target)

        if (currentRevision != expectedRevision) {
            throw DocumentProblem(
                LocalDocumentFailure.SOURCE_CHANGED,
                "Revision hiện tại không khớp revision lúc mở tệp."
            )
        }

        val staging = File.createTempFile(
            ".boszm-${UUID.randomUUID()}-",
            ".stage",
            parent
        )

        val output = FileOutputStream(staging)
        val sessionId = UUID.randomUUID().toString()

        writeSessions[sessionId] = FilesystemWriteState(
            reference = reference,
            target = target,
            staging = staging,
            output = output,
            expectedRevision = expectedRevision,
            digest = MessageDigest.getInstance("SHA-256")
        )

        LocalDocumentResult.Success(
            LocalDocumentWriteSession(
                sessionId = sessionId,
                expectedRevision = expectedRevision
            )
        )
    }

    override suspend fun writeChunk(
        sessionId: String,
        bytes: ByteArray,
        offset: Int,
        length: Int
    ): LocalDocumentResult<LocalDocumentWriteProgress> = onIo {
        if (
            offset < 0 ||
            length <= 0 ||
            offset > bytes.size ||
            length > bytes.size - offset
        ) {
            throw DocumentProblem(
                LocalDocumentFailure.INVALID_ARGUMENT,
                "Vùng dữ liệu ghi không hợp lệ."
            )
        }

        val state = writeSessions[sessionId]
            ?: throw DocumentProblem(
                LocalDocumentFailure.INVALID_SESSION,
                "Phiên ghi không tồn tại."
            )

        synchronized(state) {
            state.output.write(bytes, offset, length)
            state.digest.update(bytes, offset, length)
            state.bytesWritten += length.toLong()

            LocalDocumentResult.Success(
                LocalDocumentWriteProgress(length)
            )
        }
    }

    override suspend fun commitWrite(
        sessionId: String
    ): LocalDocumentResult<LocalDocumentWriteCommit> = onIo {
        val state = writeSessions[sessionId]
            ?: throw DocumentProblem(
                LocalDocumentFailure.INVALID_SESSION,
                "Phiên ghi không tồn tại."
            )

        synchronized(state) {
            state.output.flush()
            state.output.fd.sync()
            state.output.close()

            val currentTarget =
                resolveFilesystemFile(state.reference)

            if (filesystemRevision(currentTarget) != state.expectedRevision) {
                throw DocumentProblem(
                    LocalDocumentFailure.SOURCE_CHANGED,
                    "Tệp nguồn thay đổi trước khi commit. Bản gốc chưa bị thay thế."
                )
            }

            val expectedHash = state.digest.digest().toHex()
            val stagingHash = sha256File(state.staging)

            if (stagingHash != expectedHash) {
                throw DocumentProblem(
                    LocalDocumentFailure.INTEGRITY_CHECK_FAILED,
                    "Dữ liệu staging không khớp checksum đã ghi."
                )
            }

            val originalMode = Os.stat(currentTarget.absolutePath).st_mode
            Os.chmod(
                state.staging.absolutePath,
                originalMode and 0xFFF
            )

            // Same-directory POSIX rename. Không fallback sang copy/delete.
            // Nếu provider/filesystem từ chối rename, bản gốc vẫn được giữ.
            Os.rename(
                state.staging.absolutePath,
                currentTarget.absolutePath
            )

            writeSessions.remove(sessionId)

            val revisionAfter = filesystemRevision(currentTarget)

            LocalDocumentResult.Success(
                LocalDocumentWriteCommit(
                    bytesWritten = state.bytesWritten,
                    revisionAfter = revisionAfter,
                    replacementGuarantee =
                        com.boszm.core.domain.storage.LocalDocumentReplacementGuarantee.ATOMIC_REPLACE,
                    verification =
                        com.boszm.core.domain.storage.LocalDocumentVerification.VERIFIED
                )
            )
        }
    }

    override suspend fun abortWrite(
        sessionId: String
    ): LocalDocumentResult<Unit> = onIo {
        val state = writeSessions.remove(sessionId)
            ?: throw DocumentProblem(
                LocalDocumentFailure.INVALID_SESSION,
                "Phiên ghi không tồn tại."
            )

        synchronized(state) {
            try {
                state.output.close()
            } finally {
                if (state.staging.exists() && !state.staging.delete()) {
                    throw DocumentProblem(
                        LocalDocumentFailure.IO_ERROR,
                        "Không thể xóa staging; bản gốc không bị thay đổi."
                    )
                }
            }
        }

        LocalDocumentResult.Success(Unit)
    }

    private fun validateReference(reference: LocalDocumentReference) {
        if (reference.domainId != DOMAIN_ID) {
            throw DocumentProblem(
                LocalDocumentFailure.INVALID_REFERENCE,
                "Tài nguyên không thuộc Storage Domain LOCAL."
            )
        }

        if (reference.resourceLocator.isBlank()) {
            throw DocumentProblem(
                LocalDocumentFailure.INVALID_REFERENCE,
                "Resource locator rỗng."
            )
        }
    }

    private fun validateChunkSize(maxBytes: Int) {
        if (maxBytes <= 0 || maxBytes > MAX_CHUNK_BYTES) {
            throw DocumentProblem(
                LocalDocumentFailure.INVALID_ARGUMENT,
                "Chunk phải nằm trong khoảng 1..$MAX_CHUNK_BYTES byte."
            )
        }
    }

    private fun resolveFilesystemFile(
        reference: LocalDocumentReference
    ): File {
        if (reference.providerId != PROVIDER_FILESYSTEM) {
            throw DocumentProblem(
                LocalDocumentFailure.INVALID_REFERENCE,
                "Provider ID không khớp filesystem."
            )
        }

        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.R) {
            throw DocumentProblem(
                LocalDocumentFailure.ACCESS_DENIED,
                "Filesystem adapter yêu cầu quyền All files access trên Android 11 trở lên."
            )
        }

        if (!Environment.isExternalStorageManager()) {
            throw DocumentProblem(
                LocalDocumentFailure.PERMISSION_REVOKED,
                "Quyền All files access đã mất hoặc bị thu hồi."
            )
        }

        val uri = Uri.parse(reference.resourceLocator)

        if (uri.scheme != "file") {
            throw DocumentProblem(
                LocalDocumentFailure.INVALID_REFERENCE,
                "Filesystem locator phải dùng file://."
            )
        }

        val rawPath = uri.path
            ?: throw DocumentProblem(
                LocalDocumentFailure.INVALID_REFERENCE,
                "Filesystem locator không có đường dẫn."
            )

        val file = File(rawPath).canonicalFile

        if (!file.exists()) {
            throw DocumentProblem(
                LocalDocumentFailure.NOT_FOUND,
                "Tệp không còn tồn tại."
            )
        }

        if (!file.isFile) {
            throw DocumentProblem(
                LocalDocumentFailure.UNSUPPORTED,
                "Tài nguyên không phải tệp."
            )
        }

        val volume = availableRoots().firstOrNull {
            isWithin(file, it)
        } ?: throw DocumentProblem(
            LocalDocumentFailure.INVALID_REFERENCE,
            "Tệp nằm ngoài volume LOCAL được cấp quyền."
        )

        if (!Environment.isExternalStorageManager(file)) {
            throw DocumentProblem(
                LocalDocumentFailure.ACCESS_DENIED,
                "Android không cấp quyền truy cập vị trí tệp."
            )
        }

        if (!isWithin(file, volume) || !file.canRead()) {
            throw DocumentProblem(
                LocalDocumentFailure.ACCESS_DENIED,
                "Không thể đọc tệp hoặc tệp nằm ngoài volume hợp lệ."
            )
        }

        return file
    }

    private fun availableRoots(): List<File> {
        val candidates = mutableListOf<File>()
        candidates += Environment.getExternalStorageDirectory()

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            Environment.getStorageDirectory().listFiles()?.forEach {
                if (
                    it.name != "emulated" &&
                    it.name != "self" &&
                    it.isDirectory
                ) {
                    candidates += it
                }
            }
        }

        return candidates.mapNotNull { candidate ->
            val root = candidate.canonicalFile
            val state = Environment.getExternalStorageState(root)
            val mounted = state == Environment.MEDIA_MOUNTED ||
                state == Environment.MEDIA_MOUNTED_READ_ONLY

            if (
                mounted &&
                root.isDirectory &&
                root.canRead() &&
                Build.VERSION.SDK_INT >= Build.VERSION_CODES.R &&
                Environment.isExternalStorageManager(root)
            ) {
                root
            } else {
                null
            }
        }.distinctBy { it.path }
    }

    private fun isWithin(file: File, root: File): Boolean {
        val path = file.canonicalPath
        val rootPath = root.canonicalPath

        return path == rootPath ||
            path.startsWith(rootPath + File.separator)
    }

    private fun filesystemMetadata(file: File): LocalDocumentMetadata {
        val parent = file.parentFile

        val capabilities = buildSet {
            add(LocalDocumentCapability.READ)
            add(LocalDocumentCapability.RANDOM_ACCESS_READ)
            add(LocalDocumentCapability.METADATA)

            if (file.canWrite() && parent?.canWrite() == true) {
                add(LocalDocumentCapability.WRITE)
            }
        }

        return LocalDocumentMetadata(
            displayName = file.name,
            mimeType = URLConnection.guessContentTypeFromName(file.name)
                ?: "application/octet-stream",
            sizeBytes = file.length(),
            lastModifiedEpochMillis =
                file.lastModified().takeIf { it > 0L },
            capabilities = capabilities
        )
    }

    private fun filesystemRevision(file: File): LocalDocumentRevision {
        val fingerprint = listOf(
            file.canonicalPath,
            file.length().toString(),
            file.lastModified().toString()
        ).joinToString("|")

        return LocalDocumentRevision.Weak(
            MessageDigest.getInstance("SHA-256")
                .digest(fingerprint.toByteArray(Charsets.UTF_8))
                .toHex()
        )
    }

    private fun querySafInfo(reference: String): SafInfo {
        val rawTreeUri = preferences.getString(KEY_TREE_URI, null)
            ?: throw DocumentProblem(
                LocalDocumentFailure.PERMISSION_REVOKED,
                "Chưa kết nối cây thư mục SAF."
            )

        val treeUri = Uri.parse(rawTreeUri)
        val documentUri = Uri.parse(reference)

        if (!hasReadGrant(treeUri)) {
            throw DocumentProblem(
                LocalDocumentFailure.PERMISSION_REVOKED,
                "Quyền đọc SAF đã mất hoặc bị thu hồi."
            )
        }

        if (
            documentUri.scheme != "content" ||
            documentUri.authority != treeUri.authority ||
            !DocumentsContract.isTreeUri(documentUri) ||
            DocumentsContract.getTreeDocumentId(documentUri) !=
                DocumentsContract.getTreeDocumentId(treeUri)
        ) {
            throw DocumentProblem(
                LocalDocumentFailure.INVALID_REFERENCE,
                "Document URI không thuộc cây SAF đang kết nối."
            )
        }

        val cursor = resolver.query(
            documentUri,
            SAF_PROJECTION,
            null,
            null,
            null
        ) ?: throw DocumentProblem(
            LocalDocumentFailure.PROVIDER_UNAVAILABLE,
            "SAF provider không trả về metadata."
        )

        cursor.use {
            if (!it.moveToFirst()) {
                throw DocumentProblem(
                    LocalDocumentFailure.NOT_FOUND,
                    "Tài liệu SAF không còn tồn tại."
                )
            }

            val nameIndex = it.getColumnIndex(
                DocumentsContract.Document.COLUMN_DISPLAY_NAME
            )
            val mimeIndex = it.getColumnIndex(
                DocumentsContract.Document.COLUMN_MIME_TYPE
            )
            val sizeIndex = it.getColumnIndex(
                DocumentsContract.Document.COLUMN_SIZE
            )
            val modifiedIndex = it.getColumnIndex(
                DocumentsContract.Document.COLUMN_LAST_MODIFIED
            )

            val mime = if (mimeIndex >= 0 && !it.isNull(mimeIndex)) {
                it.getString(mimeIndex)
            } else {
                null
            }

            if (mime == DocumentsContract.Document.MIME_TYPE_DIR) {
                throw DocumentProblem(
                    LocalDocumentFailure.UNSUPPORTED,
                    "Không thể mở thư mục như một tài liệu văn bản."
                )
            }

            val name = if (nameIndex >= 0 && !it.isNull(nameIndex)) {
                it.getString(nameIndex)
            } else {
                "Không có tên"
            }

            val size = if (sizeIndex >= 0 && !it.isNull(sizeIndex)) {
                it.getLong(sizeIndex)
            } else {
                null
            }

            val modified =
                if (modifiedIndex >= 0 && !it.isNull(modifiedIndex)) {
                    it.getLong(modifiedIndex)
                } else {
                    null
                }

            SafInfo(
                treeUri = treeUri,
                documentUri = documentUri,
                displayName = name,
                mimeType = mime,
                sizeBytes = size,
                modifiedMillis = modified
            )
        }
    }

    private fun hasReadGrant(treeUri: Uri): Boolean =
        resolver.persistedUriPermissions.any {
            it.uri == treeUri && it.isReadPermission
        }

    private fun safMetadata(info: SafInfo): LocalDocumentMetadata =
        LocalDocumentMetadata(
            displayName = info.displayName,
            mimeType = info.mimeType,
            sizeBytes = info.sizeBytes,
            lastModifiedEpochMillis = info.modifiedMillis,
            capabilities = setOf(
                LocalDocumentCapability.READ,
                LocalDocumentCapability.METADATA
            )
        )

    private fun safRevision(info: SafInfo): LocalDocumentRevision {
        val fingerprint = listOf(
            info.documentUri.toString(),
            info.displayName,
            info.sizeBytes?.toString() ?: "unknown",
            info.modifiedMillis?.toString() ?: "unknown"
        ).joinToString("|")

        return LocalDocumentRevision.Weak(
            MessageDigest.getInstance("SHA-256")
                .digest(fingerprint.toByteArray(Charsets.UTF_8))
                .toHex()
        )
    }

    private fun sha256File(file: File): String {
        val digest = MessageDigest.getInstance("SHA-256")
        FileInputStream(file).use { input ->
            val buffer = ByteArray(64 * 1024)

            while (true) {
                val count = input.read(buffer)
                if (count < 0) break
                if (count > 0) digest.update(buffer, 0, count)
            }
        }

        return digest.digest().toHex()
    }

    private fun ByteArray.toHex(): String =
        joinToString("") { byte ->
            "%02x".format(byte.toInt() and 0xFF)
        }

    private suspend fun <T> onIo(
        block: () -> LocalDocumentResult<T>
    ): LocalDocumentResult<T> = withContext(Dispatchers.IO) {
        try {
            block()
        } catch (e: CancellationException) {
            throw e
        } catch (e: DocumentProblem) {
            LocalDocumentResult.Failure(e.reason, e.message)
        } catch (e: SecurityException) {
            LocalDocumentResult.Failure(
                LocalDocumentFailure.ACCESS_DENIED,
                e.message
            )
        } catch (e: FileNotFoundException) {
            LocalDocumentResult.Failure(
                LocalDocumentFailure.NOT_FOUND,
                e.message
            )
        } catch (e: UnsupportedOperationException) {
            LocalDocumentResult.Failure(
                LocalDocumentFailure.UNSUPPORTED,
                e.message
            )
        } catch (e: IllegalArgumentException) {
            LocalDocumentResult.Failure(
                LocalDocumentFailure.INVALID_REFERENCE,
                e.message
            )
        } catch (e: IOException) {
            LocalDocumentResult.Failure(
                LocalDocumentFailure.IO_ERROR,
                e.message
            )
        } catch (e: Exception) {
            LocalDocumentResult.Failure(
                LocalDocumentFailure.PROVIDER_UNAVAILABLE,
                e.message
            )
        }
    }
}
KOTLIN_SOURCE

mv -f "$SOURCE_TMP" "$SOURCE_FILE"
SOURCE_TMP=""

printf 'ADAPTER_SOURCE=WRITTEN\n'

BUILD_RESULT="FAIL"
BUILD_EXIT=125
BUILD_LOG="$TMP_ROOT/build-runner-output.log"

if bash "$SOURCE_ROOT/tools/BoszMbuild" --project "$ANDROID_ROOT" > "$BUILD_LOG" 2>&1; then
    BUILD_RESULT="PASS"
    BUILD_EXIT=0
else
    BUILD_EXIT=$?
fi

printf 'BUILD_RESULT=%s\n' "$BUILD_RESULT"
printf 'BUILD_EXIT=%s\n' "$BUILD_EXIT"
printf 'BUILD_LOG=%s\n' "$BUILD_LOG"

PROGRESS_TMP="$(mktemp "$SOURCE_ROOT/.Progress.md.XXXXXX")"
cat "$PROGRESS_FILE" > "$PROGRESS_TMP"

cat >> "$PROGRESS_TMP" <<PROGRESS_ENTRY

## $SESSION_ID - LOCAL document provider adapters

- Continues: 20261229-170052-BOSZM-LARGE-TEXT-DESIGN-01.md.
- Cloud baseline: 87190d4d94d89a6545f84b7578a5c9034d85e953.
- Scope: thêm AndroidLocalDocumentAdapter triển khai LocalDocumentPort cho Storage Domain LOCAL.
- Provider identity: LOCAL/local.filesystem cho file URI; LOCAL/local.saf cho SAF document URI.
- Filesystem: streaming read, positional read, per-session cursor, weak revision fingerprint, sibling staging, checksum verification và POSIX same-directory rename.
- Filesystem commit không fallback sang copy/delete khi atomic rename không thực hiện được.
- SAF: kiểm tra persisted read grant, authority và tree document ID ở từng thao tác; hỗ trợ đọc tuần tự.
- SAF random access: UNSUPPORTED; không giả định DocumentProvider hỗ trợ seek.
- SAF write: UNSUPPORTED cho adapter tổng quát vì chưa chứng minh staging, revision compare và atomic replacement.
- Giới hạn 256 KiB chỉ áp dụng cho từng chunk, không giới hạn tổng dung lượng tài liệu.
- CancellationException được truyền lên; lỗi provider được phân loại theo Domain contract.
- Domain, Application, LocalStoragePort, UI và dependencies: không sửa.
- Build command: bash BoszM/tools/BoszMbuild --project android/.
- Build result observed by command: $BUILD_RESULT; exit $BUILD_EXIT.
- Build output: $BUILD_LOG.
- Backup: $BACKUP_RESULT.
- Temporary output: $TMP_ROOT.
- CTRL-1 history: artifacts/command-history/$SESSION_ID.md.
- Implementation status: adapter source written; runtime behavior NOT VERIFIED.
- State: GENERATED until Bosz returns execution output.
- Updated: $(date -Iseconds).
PROGRESS_ENTRY

mv -f "$PROGRESS_TMP" "$PROGRESS_FILE"
PROGRESS_TMP=""

printf 'PROGRESS_UPDATED=YES\n'

# ============================================================
# MUTATE: CTRL-1 HISTORY
# ============================================================

HISTORY_TMP="$(mktemp "$HISTORY_DIR/.$SESSION_ID.XXXXXX")"

{
    cat <<HISTORY_HEADER
# CTRL-1 | $SESSION_ID

- Timestamp: $(date -Iseconds).
- Objective: implement LOCAL LocalDocumentPort provider adapter.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: 87190d4d94d89a6545f84b7578a5c9034d85e953.
- Continues: 20261229-170052-BOSZM-LARGE-TEXT-DESIGN-01.md.
- Approved scope: LOCAL document adapters, Progress update, APK build and CTRL-1 history.
- Files touched:
  - android/app/src/main/java/com/boszm/app/storage/AndroidLocalDocumentAdapter.kt
  - Progress.md
  - artifacts/command-history/$SESSION_ID.md
- Provider IDs:
  - LOCAL/local.filesystem
  - LOCAL/local.saf
- Filesystem: positional read, sequential read, weak revision, staged write and same-directory atomic rename.
- SAF: sequential read only; random access and generic safe write return UNSUPPORTED.
- No Domain/Application/UI/dependency modifications.
- Build command: bash BoszM/tools/BoszMbuild --project android/.
- Build result observed by command: $BUILD_RESULT.
- Build exit: $BUILD_EXIT.
- Build output: $BUILD_LOG.
- Backup: $BACKUP_RESULT.
- Temporary output: $TMP_ROOT.
- Runtime verification: NOT VERIFIED.
- State: GENERATED until Bosz returns execution output.

## Exact executed payload

\`\`\`bash
HISTORY_HEADER
    printf '%s\n' "$CTRL1_PAYLOAD"
    printf '\n%s\n' '```'
} > "$HISTORY_TMP"

mv -f "$HISTORY_TMP" "$HISTORY_FILE"
HISTORY_TMP=""

printf 'HISTORY_CREATED=%s\n' "$HISTORY_FILE"

# ============================================================
# REPORT
# ============================================================

printf '\n===== REPORT: STATION RESULTS =====\n'
printf 'SETUP=PASS\n'
printf 'MUTATE_SOURCE=PASS\n'
printf 'MUTATE_PROGRESS=PASS\n'
printf 'MUTATE_HISTORY=PASS\n'
printf 'BUILD_RESULT=%s\n' "$BUILD_RESULT"
printf 'BUILD_EXIT=%s\n' "$BUILD_EXIT"

printf '\n===== REPORT: FILES TOUCHED =====\n'
printf '%s\n' "$SOURCE_FILE" "$PROGRESS_FILE" "$HISTORY_FILE"

printf '\n===== REPORT: BACKUP =====\n'
printf '%s\n' "$BACKUP_RESULT"

printf '\n===== REPORT: BUILD OUTPUT =====\n'
tail -n 45 "$BUILD_LOG" || true

printf '\n===== REPORT: SHA256 =====\n'
sha256sum "$SOURCE_FILE" "$PROGRESS_FILE" "$HISTORY_FILE"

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

if [ "$BUILD_RESULT" != "PASS" ]; then
    exit "$BUILD_EXIT"
fi

```
