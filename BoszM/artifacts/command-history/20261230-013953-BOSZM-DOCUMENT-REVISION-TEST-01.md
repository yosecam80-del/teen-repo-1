# CTRL-1 | 20261230-013953-BOSZM-DOCUMENT-REVISION-TEST-01

- Timestamp: 2026-12-30T01:40:29+07:00.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: f0192ea40dd932c02cdfaac21165df720b6b6979.
- Continues: 20261230-011838-BOSZM-DOCUMENT-APPEND-OFFSET-REPAIR-01.
- Objective: repair repeated-save revision lifecycle and add JVM contract tests.
- Approved scope: DiskBackedDocumentEngine, Application test dependency, PieceTable contract tests, Progress and CTRL-1 history.
- Confirmed cause: expectedRevision was immutable and never advanced after successful commit.
- Repair: successful commit adopts revisionAfter; failed commit does not advance revision.
- Tests: sequential saves, external revision conflict, UTF-8 replacement boundaries.
- Test and APK build result: FAIL.
- Runner exit: 1.
- Build/test output: /data/data/com.termux/files/home/None/tmp/BoszM/20261230-013953-BOSZM-DOCUMENT-REVISION-TEST-01/test-and-build.log.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261230-013953-BOSZM-DOCUMENT-REVISION-TEST-01.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261230-013953-BOSZM-DOCUMENT-REVISION-TEST-01.
- Runtime Android/provider behavior: NOT VERIFIED.
- Previous history records remain immutable; this record documents the continuation.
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

ENGINE_FILE="$SOURCE_ROOT/android/core/application/src/main/kotlin/com/boszm/core/application/document/DiskBackedDocumentEngine.kt"
APP_GRADLE="$SOURCE_ROOT/android/core/application/build.gradle.kts"
TEST_FILE="$SOURCE_ROOT/android/core/application/src/test/kotlin/com/boszm/core/application/document/DiskBackedPieceTableTest.kt"
PROGRESS_FILE="$SOURCE_ROOT/Progress.md"
HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"

CLOUD_BASELINE="f0192ea40dd932c02cdfaac21165df720b6b6979"
PREVIOUS_SESSION="20261230-011838-BOSZM-DOCUMENT-APPEND-OFFSET-REPAIR-01"

SESSION_ID="$(date +%Y%m%d-%H%M%S)-BOSZM-DOCUMENT-REVISION-TEST-01"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION_ID"
BACKUP_ROOT="$HOME/None/backup/BoszM/$SESSION_ID"

HISTORY_FILE="$HISTORY_DIR/$SESSION_ID.md"
RUN_LOG="$TMP_ROOT/test-and-build.log"

mkdir -p "$TMP_ROOT" "$BACKUP_ROOT" "$HISTORY_DIR"
mkdir -p "$(dirname "$TEST_FILE")"

cp -p "$ENGINE_FILE" "$BACKUP_ROOT/DiskBackedDocumentEngine.kt"
cp -p "$APP_GRADLE" "$BACKUP_ROOT/application-build.gradle.kts"
cp -p "$PROGRESS_FILE" "$BACKUP_ROOT/Progress.md"

SCRIPT_PATH="${BASH_SOURCE[0]:-}"
if [ -n "$SCRIPT_PATH" ] && [ -f "$SCRIPT_PATH" ]; then
    cp -p "$SCRIPT_PATH" "$TMP_ROOT/command-payload.sh"
fi

printf 'SESSION_ID=%s\n' "$SESSION_ID"
printf 'GIT_ROOT=%s\n' "$GIT_ROOT"
printf 'SOURCE_ROOT=%s\n' "$SOURCE_ROOT"
printf 'ANDROID_ROOT=%s\n' "$ANDROID_ROOT"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"
printf 'BACKUP_ROOT=%s\n' "$BACKUP_ROOT"

# ============================================================
# MUTATE
# ============================================================

atomic_replace() {
    local source_file="$1"
    local target_file="$2"
    local target_tmp

    target_tmp="$(mktemp "$(dirname "$target_file")/.$(basename "$target_file").$SESSION_ID.XXXXXX")"
    cat "$source_file" > "$target_tmp"
    mv -f "$target_tmp" "$target_file"
}

# ------------------------------------------------------------
# 1. Advance expected revision only after successful commit.
# ------------------------------------------------------------

perl -0pe '
s/\Qprivate val expectedRevision: LocalDocumentRevision\E/private var expectedRevision: LocalDocumentRevision/
    or die "Không tìm thấy khai báo expectedRevision cần sửa.";

s/        val snapshot = synchronized\(this\) \{ pieces\.toList\(\) \}\n        val begun = documents\.beginWrite\(reference, expectedRevision\)\.result/        val (snapshot, revisionAtStart) = synchronized(this) {\n            if (closed) return failure("INVALID_SESSION", "Editor đã đóng.")\n            pieces.toList() to expectedRevision\n        }\n        val begun = documents.beginWrite(reference, revisionAtStart).result/
    or die "Không tìm thấy đoạn lấy snapshot và beginWrite.";

s/is LocalDocumentResult\.Success ->\n                    DocumentEngineResult\.Success\(committed\.value\)/is LocalDocumentResult.Success -> {\n                    synchronized(this) {\n                        expectedRevision = committed.value.revisionAfter\n                    }\n                    DocumentEngineResult.Success(committed.value)\n                }/
    or die "Không tìm thấy nhánh commit thành công.";
' "$ENGINE_FILE" > "$TMP_ROOT/DiskBackedDocumentEngine.kt"

atomic_replace "$TMP_ROOT/DiskBackedDocumentEngine.kt" "$ENGINE_FILE"

# ------------------------------------------------------------
# 2. Add JVM test dependency.
# ------------------------------------------------------------

cat > "$TMP_ROOT/application-build.gradle.kts" <<'GRADLE'
plugins {
    id("org.jetbrains.kotlin.jvm")
}

dependencies {
    implementation(project(":core:domain"))
    testImplementation(kotlin("test"))
}
GRADLE

atomic_replace "$TMP_ROOT/application-build.gradle.kts" "$APP_GRADLE"

# ------------------------------------------------------------
# 3. Contract tests: revision lifecycle, conflict, UTF-8.
# ------------------------------------------------------------

cat > "$TMP_ROOT/DiskBackedPieceTableTest.kt" <<'KOTLIN'
package com.boszm.core.application.document

import com.boszm.core.application.storage.LocalDocumentUseCases
import com.boszm.core.domain.storage.*
import kotlin.coroutines.Continuation
import kotlin.coroutines.EmptyCoroutineContext
import kotlin.coroutines.startCoroutine
import kotlin.test.Test
import kotlin.test.assertContentEquals
import kotlin.test.assertEquals
import kotlin.test.assertIs
import java.util.UUID

class DiskBackedPieceTableTest {

    @Test
    fun successfulSaveAdvancesRevisionForNextSave() = runSuspend {
        val initialRevision = LocalDocumentRevision.Weak("r0")
        val port = FakeLocalDocumentPort(
            "alpha".toByteArray(),
            initialRevision
        )
        val backing = MemoryDocumentBackingStore()

        val originalId = backing.create()
        backing.append(originalId, "alpha".toByteArray(), 0, 5)
        val additionsId = backing.create()

        val table = DiskBackedPieceTable(
            backingStore = backing,
            documents = LocalDocumentUseCases(port),
            reference = testReference(),
            expectedRevision = initialRevision,
            originalStoreId = originalId,
            additionsStoreId = additionsId,
            originalLength = 5L
        )

        assertIs<DocumentEngineResult.Success<Unit>>(
            table.replace(5L, 5L, "!")
        )

        val firstSave =
            assertIs<DocumentEngineResult.Success<LocalDocumentWriteCommit>>(
                table.save()
            )

        assertEquals(
            LocalDocumentRevision.Weak("r1"),
            firstSave.value.revisionAfter
        )

        assertIs<DocumentEngineResult.Success<Unit>>(
            table.replace(6L, 6L, "?")
        )

        val secondSave =
            assertIs<DocumentEngineResult.Success<LocalDocumentWriteCommit>>(
                table.save()
            )

        assertEquals(
            listOf(
                initialRevision,
                LocalDocumentRevision.Weak("r1")
            ),
            port.expectedRevisions
        )
        assertEquals(
            LocalDocumentRevision.Weak("r2"),
            secondSave.value.revisionAfter
        )
        assertContentEquals(
            "alpha!?".toByteArray(),
            port.sourceBytes
        )
    }

    @Test
    fun externalRevisionChangeIsRejected() = runSuspend {
        val initialRevision = LocalDocumentRevision.Weak("r0")
        val port = FakeLocalDocumentPort(
            "base".toByteArray(),
            initialRevision
        )
        val backing = MemoryDocumentBackingStore()

        val originalId = backing.create()
        backing.append(originalId, "base".toByteArray(), 0, 4)
        val additionsId = backing.create()

        val table = DiskBackedPieceTable(
            backingStore = backing,
            documents = LocalDocumentUseCases(port),
            reference = testReference(),
            expectedRevision = initialRevision,
            originalStoreId = originalId,
            additionsStoreId = additionsId,
            originalLength = 4L
        )

        port.externalReplace("outside")

        assertIs<DocumentEngineResult.Success<Unit>>(
            table.replace(4L, 4L, "!")
        )

        assertIs<DocumentEngineResult.Failure>(table.save())

        assertEquals("outside", port.sourceBytes.decodeToString())
        assertEquals(listOf(initialRevision), port.expectedRevisions)
    }

    @Test
    fun replacementPreservesUtf8CharacterBoundaries() = runSuspend {
        val original = "AéB".toByteArray()
        val revision = LocalDocumentRevision.Weak("utf8-r0")
        val port = FakeLocalDocumentPort(original, revision)
        val backing = MemoryDocumentBackingStore()

        val originalId = backing.create()
        backing.append(originalId, original, 0, original.size)
        val additionsId = backing.create()

        val table = DiskBackedPieceTable(
            backingStore = backing,
            documents = LocalDocumentUseCases(port),
            reference = testReference(),
            expectedRevision = revision,
            originalStoreId = originalId,
            additionsStoreId = additionsId,
            originalLength = original.size.toLong()
        )

        assertIs<DocumentEngineResult.Failure>(
            table.replace(2L, 2L, "X")
        )

        assertIs<DocumentEngineResult.Success<Unit>>(
            table.replace(1L, 3L, "X")
        )

        val read = assertIs<DocumentEngineResult.Success<ByteArray>>(
            table.readAt(0L, 32)
        )

        assertEquals("AXB", read.value.decodeToString())
    }

    private fun testReference() = LocalDocumentReference(
        domainId = "LOCAL",
        providerId = "TEST",
        resourceLocator = "document-1"
    )

    private fun <T> runSuspend(block: suspend () -> T): T {
        var result: Result<T>? = null

        block.startCoroutine(object : Continuation<T> {
            override val context = EmptyCoroutineContext

            override fun resumeWith(value: Result<T>) {
                result = value
            }
        })

        return checkNotNull(result).getOrThrow()
    }

    private class MemoryDocumentBackingStore : DocumentBackingStore {
        private val stores = mutableMapOf<String, ByteArray>()

        override suspend fun create(): String {
            val id = UUID.randomUUID().toString()
            stores[id] = byteArrayOf()
            return id
        }

        override suspend fun append(
            storeId: String,
            bytes: ByteArray,
            offset: Int,
            length: Int
        ): Long {
            val current = stores.getValue(storeId)
            val start = current.size.toLong()
            stores[storeId] = current + bytes.copyOfRange(
                offset,
                offset + length
            )
            return start
        }

        override suspend fun readAt(
            storeId: String,
            positionBytes: Long,
            maxBytes: Int
        ): ByteArray {
            val current = stores.getValue(storeId)
            if (positionBytes >= current.size) return byteArrayOf()

            val start = positionBytes.toInt()
            val end = minOf(current.size, start + maxBytes)
            return current.copyOfRange(start, end)
        }

        override suspend fun length(storeId: String): Long =
            stores.getValue(storeId).size.toLong()

        override suspend fun delete(storeId: String) {
            stores.remove(storeId)
        }

        override suspend fun listStoreIds(): List<String> =
            stores.keys.toList()
    }

    private class FakeLocalDocumentPort(
        var sourceBytes: ByteArray,
        var revision: LocalDocumentRevision
    ) : LocalDocumentPort {

        private data class PendingWrite(
            val expectedRevision: LocalDocumentRevision,
            var bytes: ByteArray = byteArrayOf()
        )

        private val writes = mutableMapOf<String, PendingWrite>()
        val expectedRevisions = mutableListOf<LocalDocumentRevision>()
        private var revisionCounter = 0

        fun externalReplace(text: String) {
            sourceBytes = text.toByteArray()
            revision = LocalDocumentRevision.Weak("external")
        }

        override suspend fun openRead(
            reference: LocalDocumentReference
        ): LocalDocumentResult<LocalDocumentReadSession> =
            unsupported()

        override suspend fun readNext(
            sessionId: String,
            maxBytes: Int
        ): LocalDocumentResult<LocalDocumentReadChunk> =
            unsupported()

        override suspend fun readAt(
            sessionId: String,
            positionBytes: Long,
            maxBytes: Int
        ): LocalDocumentResult<LocalDocumentReadChunk> =
            unsupported()

        override suspend fun closeRead(
            sessionId: String
        ): LocalDocumentResult<Unit> =
            LocalDocumentResult.Success(Unit)

        override suspend fun beginWrite(
            reference: LocalDocumentReference,
            expectedRevision: LocalDocumentRevision
        ): LocalDocumentResult<LocalDocumentWriteSession> {
            expectedRevisions.add(expectedRevision)

            if (expectedRevision != revision) {
                return LocalDocumentResult.Failure(
                    LocalDocumentFailure.SOURCE_CHANGED
                )
            }

            val id = UUID.randomUUID().toString()
            writes[id] = PendingWrite(expectedRevision)

            return LocalDocumentResult.Success(
                LocalDocumentWriteSession(id, expectedRevision)
            )
        }

        override suspend fun writeChunk(
            sessionId: String,
            bytes: ByteArray,
            offset: Int,
            length: Int
        ): LocalDocumentResult<LocalDocumentWriteProgress> {
            val pending = writes[sessionId]
                ?: return LocalDocumentResult.Failure(
                    LocalDocumentFailure.INVALID_SESSION
                )

            pending.bytes += bytes.copyOfRange(offset, offset + length)

            return LocalDocumentResult.Success(
                LocalDocumentWriteProgress(length)
            )
        }

        override suspend fun commitWrite(
            sessionId: String
        ): LocalDocumentResult<LocalDocumentWriteCommit> {
            val pending = writes.remove(sessionId)
                ?: return LocalDocumentResult.Failure(
                    LocalDocumentFailure.INVALID_SESSION
                )

            if (pending.expectedRevision != revision) {
                return LocalDocumentResult.Failure(
                    LocalDocumentFailure.SOURCE_CHANGED
                )
            }

            sourceBytes = pending.bytes
            revisionCounter++

            val nextRevision =
                LocalDocumentRevision.Weak("r$revisionCounter")
            revision = nextRevision

            return LocalDocumentResult.Success(
                LocalDocumentWriteCommit(
                    bytesWritten = sourceBytes.size.toLong(),
                    revisionAfter = nextRevision,
                    replacementGuarantee =
                        LocalDocumentReplacementGuarantee.PROVIDER_MANAGED,
                    verification = LocalDocumentVerification.VERIFIED
                )
            )
        }

        override suspend fun abortWrite(
            sessionId: String
        ): LocalDocumentResult<Unit> {
            writes.remove(sessionId)
            return LocalDocumentResult.Success(Unit)
        }

        private fun <T> unsupported(): LocalDocumentResult<T> =
            LocalDocumentResult.Failure(LocalDocumentFailure.UNSUPPORTED)
    }
}
KOTLIN

atomic_replace "$TMP_ROOT/DiskBackedPieceTableTest.kt" "$TEST_FILE"

# ------------------------------------------------------------
# 4. Run JVM contract tests and production APK build.
# ------------------------------------------------------------

TEST_AND_BUILD_RESULT="FAIL"
TEST_AND_BUILD_EXIT=125

if bash "$SOURCE_ROOT/tools/BoszMbuild" \
    --project "$ANDROID_ROOT" \
    :core:application:test \
    :app:assembleDebug > "$RUN_LOG" 2>&1; then
    TEST_AND_BUILD_RESULT="PASS"
    TEST_AND_BUILD_EXIT=0
else
    TEST_AND_BUILD_EXIT=$?
fi

UPDATED_AT="$(date -Iseconds)"

# ------------------------------------------------------------
# 5. Update Progress atomically.
# ------------------------------------------------------------

cp "$PROGRESS_FILE" "$TMP_ROOT/Progress.md"

cat >> "$TMP_ROOT/Progress.md" <<PROGRESS_ENTRY

## $SESSION_ID - Document Engine revision lifecycle and contract tests

- Continues: $PREVIOUS_SESSION.
- Cloud baseline: $CLOUD_BASELINE.
- Confirmed defect: PieceTable retained the opening revision after a successful save; subsequent saves reused a stale revision.
- Repair: capture the revision used by each save; adopt commit.revisionAfter only after successful commit.
- Failure/conflict: current expected revision remains unchanged.
- Tests added: sequential saves, external revision conflict, UTF-8 replacement boundaries.
- Test and APK build result: $TEST_AND_BUILD_RESULT.
- Runner exit: $TEST_AND_BUILD_EXIT.
- Runtime Android/provider behavior: NOT VERIFIED.
- Reader/Editor UI: NOT IMPLEMENTED.
- Backup: $BACKUP_ROOT.
- Temporary output: $TMP_ROOT.
- CTRL-1 history: artifacts/command-history/$SESSION_ID.md.
- Updated: $UPDATED_AT.
PROGRESS_ENTRY

atomic_replace "$TMP_ROOT/Progress.md" "$PROGRESS_FILE"

# ------------------------------------------------------------
# 6. Create immutable CTRL-1 history.
# ------------------------------------------------------------

HISTORY_TMP="$(mktemp "$HISTORY_DIR/.$SESSION_ID.XXXXXX")"

{
    cat <<HISTORY_HEADER
# CTRL-1 | $SESSION_ID

- Timestamp: $UPDATED_AT.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: $CLOUD_BASELINE.
- Continues: $PREVIOUS_SESSION.
- Objective: repair repeated-save revision lifecycle and add JVM contract tests.
- Approved scope: DiskBackedDocumentEngine, Application test dependency, PieceTable contract tests, Progress and CTRL-1 history.
- Confirmed cause: expectedRevision was immutable and never advanced after successful commit.
- Repair: successful commit adopts revisionAfter; failed commit does not advance revision.
- Tests: sequential saves, external revision conflict, UTF-8 replacement boundaries.
- Test and APK build result: $TEST_AND_BUILD_RESULT.
- Runner exit: $TEST_AND_BUILD_EXIT.
- Build/test output: $RUN_LOG.
- Backup: $BACKUP_ROOT.
- Temporary output: $TMP_ROOT.
- Runtime Android/provider behavior: NOT VERIFIED.
- Previous history records remain immutable; this record documents the continuation.
- State: GENERATED until Bosz returns execution output.

## Exact command payload

HISTORY_HEADER

    if [ -f "$TMP_ROOT/command-payload.sh" ]; then
        cat "$TMP_ROOT/command-payload.sh"
    else
        printf '%s\n' 'Original script path was not exposed by the execution host.'
    fi
} > "$HISTORY_TMP"

mv -f "$HISTORY_TMP" "$HISTORY_FILE"

# ============================================================
# REPORT
# ============================================================

printf '\n===== REPORT: STATION RESULTS =====\n'
printf 'SETUP=PASS\n'
printf 'MUTATE_ENGINE_REVISION=PASS\n'
printf 'MUTATE_APPLICATION_TEST_DEPENDENCY=PASS\n'
printf 'MUTATE_CONTRACT_TESTS=PASS\n'
printf 'MUTATE_PROGRESS=PASS\n'
printf 'MUTATE_HISTORY=PASS\n'
printf 'TEST_AND_BUILD_RESULT=%s\n' "$TEST_AND_BUILD_RESULT"
printf 'TEST_AND_BUILD_EXIT=%s\n' "$TEST_AND_BUILD_EXIT"

printf '\n===== REPORT: FILES TOUCHED =====\n'
printf '%s\n' \
    "$ENGINE_FILE" \
    "$APP_GRADLE" \
    "$TEST_FILE" \
    "$PROGRESS_FILE" \
    "$HISTORY_FILE"

printf '\n===== REPORT: BACKUP =====\n'
printf '%s\n' "$BACKUP_ROOT"

printf '\n===== REPORT: TEST AND BUILD OUTPUT =====\n'
tail -n 100 "$RUN_LOG" || true

printf '\n===== REPORT: SHA256 =====\n'
sha256sum \
    "$ENGINE_FILE" \
    "$APP_GRADLE" \
    "$TEST_FILE" \
    "$PROGRESS_FILE" \
    "$HISTORY_FILE"

printf '\n===== REPORT: GIT STATUS =====\n'
git -C "$GIT_ROOT" status -s

printf '\n===== REPORT: DIFF STAT =====\n'
git -C "$GIT_ROOT" diff HEAD --stat

printf '\n===== FINAL RESULT =====\n'
printf 'SESSION_ID=%s\n' "$SESSION_ID"
printf 'TEST_AND_BUILD_RESULT=%s\n' "$TEST_AND_BUILD_RESULT"
printf 'TEST_AND_BUILD_EXIT=%s\n' "$TEST_AND_BUILD_EXIT"
printf 'HISTORY=%s\n' "$HISTORY_FILE"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"
printf 'BACKUP_ROOT=%s\n' "$BACKUP_ROOT"

exit "$TEST_AND_BUILD_EXIT"
__ww_rc=$?
# Cleanup trace/trap
set +x 2>/dev/null || true
exec 10>&- 2>/dev/null || true
trap - DEBUG 2>/dev/null || true
exit "$__ww_rc"
