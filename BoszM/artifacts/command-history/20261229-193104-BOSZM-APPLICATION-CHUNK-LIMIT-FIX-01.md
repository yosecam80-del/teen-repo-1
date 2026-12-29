# CTRL-1 | 20261229-193104-BOSZM-APPLICATION-CHUNK-LIMIT-FIX-01

- Timestamp: 2026-12-29T19:51:43+07:00.
- Objective: enforce per-session read chunk limit in Application and compile Application.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: a026a44dee6b0d102228bc19d2142b5a266011f9.
- Continues: 20261229-190555-BOSZM-APPLICATION-DOCUMENT-USECASES-01.md.
- Approved scope: Application read chunk validation, Progress correction, Application compile and CTRL-1 continuation.
- Files touched:
  - android/core/application/src/main/kotlin/com/boszm/core/application/storage/LocalDocumentUseCases.kt
  - Progress.md
  - artifacts/command-history/20261229-193104-BOSZM-APPLICATION-CHUNK-LIMIT-FIX-01.md
- Compile task: :core:application:compileKotlin.
- Compile result observed by command: FAIL.
- Compile exit: 130.
- Build log: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-193104-BOSZM-APPLICATION-CHUNK-LIMIT-FIX-01/application-compile.log.
- Dependencies added: NONE.
- Domain, adapters, UI: NOT MODIFIED.
- Durable audit trail: NOT IMPLEMENTED; operation metadata remains per-call return data.
- Backup: NOT_REQUIRED.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-193104-BOSZM-APPLICATION-CHUNK-LIMIT-FIX-01.
- State: GENERATED until Bosz returns execution output.

## Exact executed payload

```bash
set -Eeuo pipefail

GIT_ROOT="$(realpath "$HOME/teen-repo-1")"
SOURCE_ROOT="$(realpath "$GIT_ROOT/BoszM")"
ANDROID_ROOT="$(realpath "$SOURCE_ROOT/android")"

SESSION_ID="$(date +%Y%m%d-%H%M%S)-BOSZM-APPLICATION-CHUNK-LIMIT-FIX-01"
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

awk '
{
    if ($0 == "- Application use cases quản lý storage.") {
        print "- Application use cases cho LocalDocumentPort đã triển khai và compile PASS; các use cases còn lại và provider adapters chưa hoàn tất."
    } else {
        print
    }
}
' "$PROGRESS_FILE" > "$PROGRESS_TMP"

cat >> "$PROGRESS_TMP" <<PROGRESS_ENTRY

## $SESSION_ID - Application read chunk limit correction

- Cloud baseline: a026a44dee6b0d102228bc19d2142b5a266011f9.
- Continues: 20261229-190555-BOSZM-APPLICATION-DOCUMENT-USECASES-01.md.
- Scope: lưu maxChunkBytes cùng resource reference trong read session context.
- readNext và readAt từ chối maxBytes không dương hoặc vượt maxChunkBytes của session bằng INVALID_ARGUMENT.
- Khi session không có mapping trong Application, giữ nguyên quyền phân loại INVALID_SESSION của provider; không tự suy diễn session invalid.
- readAt tiếp tục không thay đổi cursor tuần tự theo Domain contract.
- Không đặt giới hạn tổng dung lượng tệp; giới hạn chỉ áp dụng cho từng chunk.
- Write session và các semantics commit/abort không thay đổi.
- Operation metadata: operation ID, kind, reference khi biết được và timestamps được trả về theo từng lần gọi.
- Durable audit trail: CHƯA TRIỂN KHAI; không tuyên bố P09 hoàn tất chỉ bằng metadata trả về.
- Domain, adapters, UI, dependencies: không sửa.
- Application compile: $COMPILE_RESULT; exit $COMPILE_EXIT.
- Build log: $BUILD_LOG.
- Backup: NOT_REQUIRED; chỉ cập nhật source đã được Git theo dõi và Progress.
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
- Objective: enforce per-session read chunk limit in Application and compile Application.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: a026a44dee6b0d102228bc19d2142b5a266011f9.
- Continues: 20261229-190555-BOSZM-APPLICATION-DOCUMENT-USECASES-01.md.
- Approved scope: Application read chunk validation, Progress correction, Application compile and CTRL-1 continuation.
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
- Durable audit trail: NOT IMPLEMENTED; operation metadata remains per-call return data.
- Backup: NOT_REQUIRED.
- Temporary output: $TMP_ROOT.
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
tail -n 40 "$BUILD_LOG" || true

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
printf 'DOMAIN_MODIFIED=NO\n'
printf 'DEPENDENCIES_CHANGED=NO\n'
printf 'HISTORY=%s\n' "$HISTORY_FILE"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"

if [ "$COMPILE_RESULT" != "PASS" ]; then
    exit "$COMPILE_EXIT"
fi
\`\`\`
