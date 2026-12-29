# CTRL-1 | 20261229-190555-BOSZM-APPLICATION-DOCUMENT-USECASES-01

- Timestamp: 2026-12-29T19:06:14+07:00.
- Objective: triển khai Application use cases cho LocalDocumentPort và compile module Application.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: 86b69dcba693e7d8918ad5752616ae99d000f134.
- Continues: 20261229-182652-BOSZM-DOMAIN-COMPILE-CTRL1-01.md.
- Approved scope: Application document use cases, compile Application, cập nhật Progress và tạo continuation history.
- Files touched:
  - android/core/application/src/main/kotlin/com/boszm/core/application/storage/LocalDocumentUseCases.kt
  - Progress.md
  - artifacts/command-history/20261229-190555-BOSZM-APPLICATION-DOCUMENT-USECASES-01.md
- Compile task: :core:application:compileKotlin.
- Compile result observed by command: PASS.
- Compile exit: 0.
- Build log: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-190555-BOSZM-APPLICATION-DOCUMENT-USECASES-01/application-compile.log.
- Dependencies added: NONE.
- Domain, adapters, UI: NOT MODIFIED.
- Backup: NOT_REQUIRED.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-190555-BOSZM-APPLICATION-DOCUMENT-USECASES-01.
- Previous CTRL-1 defect: record 20261229-182652 lưu payload không nguyên vẹn; continuation này bổ sung payload thực thi bên dưới, không sửa record cũ.
- State: GENERATED until Bosz returns execution output.

## Exact executed payload

```bash
set -Eeuo pipefail

GIT_ROOT="$(realpath "$HOME/teen-repo-1")"
SOURCE_ROOT="$(realpath "$GIT_ROOT/BoszM")"
ANDROID_ROOT="$(realpath "$SOURCE_ROOT/android")"

SESSION_ID="$(date +%Y%m%d-%H%M%S)-BOSZM-APPLICATION-DOCUMENT-USECASES-01"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION_ID"
APP_STORAGE_DIR="$SOURCE_ROOT/android/core/application/src/main/kotlin/com/boszm/core/application/storage"
SOURCE_FILE="$APP_STORAGE_DIR/LocalDocumentUseCases.kt"
PROGRESS_FILE="$SOURCE_ROOT/Progress.md"
HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"
HISTORY_FILE="$HISTORY_DIR/$SESSION_ID.md"
BUILD_LOG="$TMP_ROOT/application-compile.log"

mkdir -p "$TMP_ROOT" "$APP_STORAGE_DIR" "$HISTORY_DIR"

printf 'SESSION_ID=%s\n' "$SESSION_ID"
printf 'GIT_ROOT=%s\n' "$GIT_ROOT"
printf 'SOURCE_ROOT=%s\n' "$SOURCE_ROOT"
printf 'ANDROID_ROOT=%s\n' "$ANDROID_ROOT"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"

printf '\n===== MUTATE: APPLICATION SOURCE =====\n'

SOURCE_TMP="$(mktemp "$APP_STORAGE_DIR/.LocalDocumentUseCases.kt.XXXXXX")"

cat > "$SOURCE_TMP" <<'KOTLIN_SOURCE'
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
KOTLIN_SOURCE

mv -f "$SOURCE_TMP" "$SOURCE_FILE"

printf 'APPLICATION_SOURCE=WRITTEN\n'

printf '\n===== MUTATE: APPLICATION COMPILE =====\n'

COMPILE_RESULT=FAIL
COMPILE_EXIT=125

if gradle \
    -p "$ANDROID_ROOT" \
    --no-daemon \
    --console=plain \
    :core:application:compileKotlin \
    > "$BUILD_LOG" 2>&1
then
    COMPILE_RESULT=PASS
    COMPILE_EXIT=0
else
    COMPILE_EXIT=$?
fi

printf 'COMPILE_RESULT=%s\n' "$COMPILE_RESULT"
printf 'COMPILE_EXIT=%s\n' "$COMPILE_EXIT"
printf 'BUILD_LOG=%s\n' "$BUILD_LOG"

printf '\n===== MUTATE: PROGRESS =====\n'

PROGRESS_TMP="$(mktemp "$SOURCE_ROOT/.Progress.md.XXXXXX")"
cat "$PROGRESS_FILE" > "$PROGRESS_TMP"

cat >> "$PROGRESS_TMP" <<PROGRESS_ENTRY

## $SESSION_ID - Application document use cases

- Cloud baseline: 86b69dcba693e7d8918ad5752616ae99d000f134.
- Continues: 20261229-182652-BOSZM-DOMAIN-COMPILE-CTRL1-01.md.
- Scope: thêm Application orchestration cho LocalDocumentPort.
- Source: android/core/application/src/main/kotlin/com/boszm/core/application/storage/LocalDocumentUseCases.kt.
- Use cases: openRead, readNext, readAt, closeRead, beginWrite, writeChunk, commitWrite, abortWrite.
- Session mapping: giữ resource reference theo session ID; chỉ xóa mapping sau close, commit hoặc abort thành công.
- Operation observability: mỗi lần gọi trả operation ID, loại thao tác, resource reference khi biết được và timestamp.
- Validation: maxBytes, positionBytes, offset và length; lỗi đầu vào trả INVALID_ARGUMENT.
- Provider semantics: giữ nguyên result, revision, replacement guarantee và verification từ Domain port.
- Cancellation: không bắt hoặc chuyển đổi CancellationException.
- File size: không đặt giới hạn tổng dung lượng; maxBytes chỉ là giới hạn mỗi chunk do caller yêu cầu.
- Dependencies: không thêm.
- Domain, adapters, UI: không sửa.
- Application compile: $COMPILE_RESULT; exit $COMPILE_EXIT.
- Build log: $BUILD_LOG.
- Backup: NOT_REQUIRED; chỉ thêm source mới và cập nhật Progress.
- Temporary output: $TMP_ROOT.
- CTRL-1 history: artifacts/command-history/$SESSION_ID.md.
- State: GENERATED until Bosz returns execution output.
- Updated: $(date -Iseconds).
PROGRESS_ENTRY

mv -f "$PROGRESS_TMP" "$PROGRESS_FILE"

printf 'PROGRESS_UPDATED=YES\n'

printf '\n===== MUTATE: CTRL-1 HISTORY =====\n'

HISTORY_TMP="$(mktemp "$HISTORY_DIR/.$SESSION_ID.XXXXXX")"

{
    cat <<HISTORY_HEADER
# CTRL-1 | $SESSION_ID

- Timestamp: $(date -Iseconds).
- Objective: triển khai Application use cases cho LocalDocumentPort và compile module Application.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: 86b69dcba693e7d8918ad5752616ae99d000f134.
- Continues: 20261229-182652-BOSZM-DOMAIN-COMPILE-CTRL1-01.md.
- Approved scope: Application document use cases, compile Application, cập nhật Progress và tạo continuation history.
- Files touched:
  - android/core/application/src/main/kotlin/com/boszm/core/application/storage/LocalDocumentUseCases.kt
  - Progress.md
  - artifacts/command-history/$SESSION_ID.md
- Compile task: :core:application:compileKotlin.
- Compile result observed by command: $COMPILE_RESULT.
- Compile exit: $COMPILE_EXIT.
- Build log: $BUILD_LOG.
- Dependencies added: NONE.
- Domain, adapters, UI: NOT MODIFIED.
- Backup: NOT_REQUIRED.
- Temporary output: $TMP_ROOT.
- Previous CTRL-1 defect: record 20261229-182652 lưu payload không nguyên vẹn; continuation này bổ sung payload thực thi bên dưới, không sửa record cũ.
- State: GENERATED until Bosz returns execution output.

## Exact executed payload

\`\`\`bash
HISTORY_HEADER
    printf '%s\n' "$CTRL1_PAYLOAD"
    cat <<'HISTORY_FOOTER'
\`\`\`
HISTORY_FOOTER
} > "$HISTORY_TMP"

mv -f "$HISTORY_TMP" "$HISTORY_FILE"

printf 'HISTORY_CREATED=%s\n' "$HISTORY_FILE"

printf '\n===== REPORT: COMPILE LOG =====\n'
tail -n 35 "$BUILD_LOG" || true

printf '\n===== REPORT: FILES TOUCHED =====\n'
printf '%s\n' "$SOURCE_FILE" "$PROGRESS_FILE" "$HISTORY_FILE"

printf '\n===== REPORT: BACKUP =====\n'
printf 'BACKUP=NOT_REQUIRED\n'

printf '\n===== REPORT: SHA256 =====\n'
sha256sum "$SOURCE_FILE" "$PROGRESS_FILE" "$HISTORY_FILE"

printf '\n===== REPORT: GIT STATUS =====\n'
git -C "$GIT_ROOT" status -s

printf '\n===== REPORT: DIFF STAT =====\n'
git -C "$GIT_ROOT" diff HEAD --stat

printf '\n===== FINAL RESULT =====\n'
printf 'SESSION_ID=%s\n' "$SESSION_ID"
printf 'COMPILE_RESULT=%s\n' "$COMPILE_RESULT"
printf 'COMPILE_EXIT=%s\n' "$COMPILE_EXIT"
printf 'APPLICATION_SOURCE_MODIFIED=YES\n'
printf 'DEPENDENCIES_CHANGED=NO\n'
printf 'HISTORY=%s\n' "$HISTORY_FILE"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"

if [ "$COMPILE_RESULT" != "PASS" ]; then
    exit "$COMPILE_EXIT"
fi
\`\`\`
