# CTRL-1 | 20261229-171243-BOSZM-DOMAIN-DOCUMENT-CONTRACT-01

- Timestamp: 2026-12-29T17:12:44+07:00.
- Objective: tạo Domain contract cho document streaming.
- Approved scope: chỉ thêm LocalDocumentPort.kt, cập nhật Progress.md và tạo record CTRL-1.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: 038c5ebfc9176767efc33424a86df3b492f5db3a.
- Source root: BoszM/.
- Files touched: android/core/domain/src/main/kotlin/com/boszm/core/domain/storage/LocalDocumentPort.kt; Progress.md; artifacts/command-history/20261229-171243-BOSZM-DOMAIN-DOCUMENT-CONTRACT-01.md.
- Backup: NOT_REQUIRED; source file là file mới, Progress được Git theo dõi.
- Temporary output: None/tmp/BoszM/20261229-171243-BOSZM-DOMAIN-DOCUMENT-CONTRACT-01.
- Continues: 20261229-170052-BOSZM-LARGE-TEXT-DESIGN-01.md.
- Dependencies added: NONE.
- Tests added: NONE; baseline chưa có test source.
- Execution status: GENERATED until Bosz returns output.

## Exact mutation payload

```bash
#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

DOMAIN_DIR="$SOURCE_ROOT/android/core/domain/src/main/kotlin/com/boszm/core/domain/storage"
PROGRESS="$SOURCE_ROOT/Progress.md"

# ============================================================
# MUTATE
# ============================================================

DOMAIN_TMP="$(mktemp "$DOMAIN_DIR/.LocalDocumentPort.kt.XXXXXX")"

cat > "$DOMAIN_TMP" <<'KOTLIN'
package com.boszm.core.domain.storage

/**
 * Identity của tài nguyên trong một Storage Domain và provider cụ thể.
 *
 * resourceLocator là opaque provider locator, không mặc định là absolute path.
 * displayName không tham gia định danh tài nguyên.
 */
data class LocalDocumentReference(
    val domainId: String,
    val providerId: String,
    val resourceLocator: String
)

/**
 * Capability quan sát được của tài nguyên.
 * Adapter vẫn phải xác minh permission và capability tại thời điểm thao tác.
 */
enum class LocalDocumentCapability {
    READ,
    RANDOM_ACCESS_READ,
    WRITE,
    METADATA
}

data class LocalDocumentMetadata(
    val displayName: String,
    val mimeType: String?,
    val sizeBytes: Long?,
    val lastModifiedEpochMillis: Long?,
    val capabilities: Set<LocalDocumentCapability>
)

/**
 * Revision không được suy diễn từ filename.
 *
 * STRONG: provider token đủ mạnh để nhận diện revision theo semantics provider.
 * WEAK: fingerprint chỉ hỗ trợ phát hiện thay đổi với độ tin cậy hạn chế.
 * UNAVAILABLE: provider không cung cấp dữ liệu revision đáng tin cậy.
 */
sealed interface LocalDocumentRevision {
    data class Strong(val providerToken: String) : LocalDocumentRevision
    data class Weak(val fingerprint: String) : LocalDocumentRevision
    data class Unavailable(val reason: String? = null) : LocalDocumentRevision
}

data class LocalDocumentReadSession(
    val sessionId: String,
    val metadata: LocalDocumentMetadata,
    val revision: LocalDocumentRevision,
    val maxChunkBytes: Int
)

/**
 * bytes là vùng dữ liệu được chuyển quyền sở hữu cho caller.
 * Adapter không được tái sử dụng hoặc sửa đổi mảng sau khi trả kết quả.
 *
 * totalBytesRead là tổng số byte đã đọc trong session tuần tự.
 * endOfDocument phân biệt EOF với chunk rỗng chưa kết thúc.
 */
data class LocalDocumentReadChunk(
    val bytes: ByteArray,
    val totalBytesRead: Long,
    val endOfDocument: Boolean
)

/**
 * Write session ghi vào vùng staging/provider transaction.
 * Không được mặc định rằng staging đồng nghĩa atomic replace.
 */
data class LocalDocumentWriteSession(
    val sessionId: String,
    val expectedRevision: LocalDocumentRevision
)

/**
 * Số byte adapter đã nhận từ lần writeChunk.
 * Có thể nhỏ hơn requested length; caller phải xử lý phần còn lại.
 */
data class LocalDocumentWriteProgress(
    val bytesAccepted: Int
)

enum class LocalDocumentReplacementGuarantee {
    ATOMIC_REPLACE,
    PROVIDER_MANAGED,
    NON_ATOMIC,
    UNSUPPORTED
}

enum class LocalDocumentVerification {
    VERIFIED,
    NOT_VERIFIABLE
}

data class LocalDocumentWriteCommit(
    val bytesWritten: Long,
    val revisionAfter: LocalDocumentRevision,
    val replacementGuarantee: LocalDocumentReplacementGuarantee,
    val verification: LocalDocumentVerification
)

enum class LocalDocumentFailure {
    ACCESS_DENIED,
    PERMISSION_REVOKED,
    NOT_FOUND,
    UNSUPPORTED,
    PROVIDER_UNAVAILABLE,
    INVALID_REFERENCE,
    IO_ERROR,
    CONFLICT,
    SOURCE_CHANGED,
    PARTIAL_WRITE,
    INTEGRITY_CHECK_FAILED,
    INVALID_SESSION,
    INVALID_ARGUMENT
}

sealed interface LocalDocumentResult<out T> {
    data class Success<T>(val value: T) : LocalDocumentResult<T>

    data class Failure(
        val reason: LocalDocumentFailure,
        val detail: String? = null
    ) : LocalDocumentResult<Nothing>
}

/**
 * Provider-neutral document streaming contract.
 *
 * - Mỗi sessionId chỉ có ý nghĩa trong provider tạo ra nó.
 * - readNext đọc tuần tự và cập nhật totalBytesRead.
 * - readAt đọc theo vị trí độc lập, không thay đổi cursor tuần tự.
 * - Provider không hỗ trợ random access phải trả UNSUPPORTED.
 * - maxBytes phải dương và không vượt giới hạn chunk của session.
 * - writeChunk có thể nhận một phần dữ liệu; bytesAccepted phải chính xác.
 * - beginWrite phải giữ nguyên bản gốc cho tới khi commit theo semantics
 *   mà provider thực sự hỗ trợ.
 * - commitWrite phải đối chiếu expectedRevision theo khả năng provider.
 * - Không được tuyên bố atomic replace hoặc compare-and-swap nếu provider
 *   không bảo đảm.
 * - abortWrite phải hủy staging khi provider còn khả năng hủy.
 * - CancellationException phải được truyền lên, không đổi thành Failure.
 *
 * Operation ID, audit trail và trạng thái nghiệp vụ thuộc Application Layer,
 * không được giả lập bằng sessionId của storage adapter.
 */
interface LocalDocumentPort {

    suspend fun openRead(
        reference: LocalDocumentReference
    ): LocalDocumentResult<LocalDocumentReadSession>

    suspend fun readNext(
        sessionId: String,
        maxBytes: Int
    ): LocalDocumentResult<LocalDocumentReadChunk>

    suspend fun readAt(
        sessionId: String,
        positionBytes: Long,
        maxBytes: Int
    ): LocalDocumentResult<LocalDocumentReadChunk>

    suspend fun closeRead(
        sessionId: String
    ): LocalDocumentResult<Unit>

    suspend fun beginWrite(
        reference: LocalDocumentReference,
        expectedRevision: LocalDocumentRevision
    ): LocalDocumentResult<LocalDocumentWriteSession>

    suspend fun writeChunk(
        sessionId: String,
        bytes: ByteArray,
        offset: Int,
        length: Int
    ): LocalDocumentResult<LocalDocumentWriteProgress>

    suspend fun commitWrite(
        sessionId: String
    ): LocalDocumentResult<LocalDocumentWriteCommit>

    suspend fun abortWrite(
        sessionId: String
    ): LocalDocumentResult<Unit>
}
KOTLIN

mv -f "$DOMAIN_TMP" "$DOMAIN_DIR/LocalDocumentPort.kt"

PROGRESS_TMP="$(mktemp "$SOURCE_ROOT/.Progress.md.XXXXXX")"
cat "$PROGRESS" > "$PROGRESS_TMP"

cat >> "$PROGRESS_TMP" <<PROGRESS_ENTRY

## $SESSION_ID - Domain document contract

- Approval: Bosz đã duyệt lát cắt Domain contract độc lập.
- Cloud baseline: 038c5ebfc9176767efc33424a86df3b492f5db3a.
- Implementation status: IN PROGRESS.
- Slice: tạo LocalDocumentPort cho streaming read, positional read, revision, chunk write, commit và abort.
- LocalStoragePort: giữ nguyên, không sửa.
- Domain dependency: không thêm dependency.
- Android adapter, SAF adapter, Application use cases, UI: chưa triển khai.
- Test source: Cloud baseline chưa có test source; không tự thêm test framework hoặc dependency.
- Storage scope: LOCAL design only; TERMUX adapter không thuộc lát cắt này.
- Files touched: android/core/domain/src/main/kotlin/com/boszm/core/domain/storage/LocalDocumentPort.kt; Progress.md; artifacts/command-history/$SESSION_ID.md.
- Backup: không tạo; chỉ thêm source file mới và cập nhật Progress được Git theo dõi.
- Temporary output: None/tmp/BoszM/$SESSION_ID.
- Continues: artifacts/command-history/20261229-170052-BOSZM-LARGE-TEXT-DESIGN-01.md.
- Previous design execution: Bosz đã gửi output xác nhận PASS trong phiên trước.
- Next: triển khai Application use cases sau khi lát cắt Domain được kiểm tra.
- State: GENERATED until Bosz returns execution output.
- Updated: $(date -Iseconds).
PROGRESS_ENTRY

mv -f "$PROGRESS_TMP" "$PROGRESS"
```
