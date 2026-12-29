# CTRL-1 | 20261229-231744-BOSZM-LOCAL-WRITE-LIFECYCLE-01

- Timestamp: 2026-12-29T23:18:21+07:00.
- Objective: harden LOCAL filesystem write lifecycle and commit semantics.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: cee6e44b5c49a33568fb48675f4acb0dafceb635.
- Continues: 20261229-225645-BOSZM-LOCAL-DOCUMENT-ADAPTER-01.
- Approved scope: adapter write lifecycle, Progress update, APK build and CTRL-1 history.
- Source changes: beginWrite staging cleanup; writeChunk session synchronization; commitWrite cleanup and precomputed revision; abortWrite synchronization; stronger weak filesystem fingerprint.
- SAF, Domain, Application, UI and dependencies: unchanged.
- Build result: PASS.
- Build exit: 0.
- Build output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-231744-BOSZM-LOCAL-WRITE-LIFECYCLE-01/build-runner-output.log.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261229-231744-BOSZM-LOCAL-WRITE-LIFECYCLE-01.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-231744-BOSZM-LOCAL-WRITE-LIFECYCLE-01.
- Runtime behavior: NOT VERIFIED.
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

SESSION_ID="$(date +%Y%m%d-%H%M%S)-BOSZM-LOCAL-WRITE-LIFECYCLE-01"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION_ID"
BACKUP_ROOT="$HOME/None/backup/BoszM/$SESSION_ID"

SOURCE_FILE="$SOURCE_ROOT/android/app/src/main/java/com/boszm/app/storage/AndroidLocalDocumentAdapter.kt"
PROGRESS_FILE="$SOURCE_ROOT/Progress.md"
HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"
HISTORY_FILE="$HISTORY_DIR/$SESSION_ID.md"
BUILD_LOG="$TMP_ROOT/build-runner-output.log"

mkdir -p "$TMP_ROOT" "$BACKUP_ROOT" "$HISTORY_DIR"

cp -p "$SOURCE_FILE" "$BACKUP_ROOT/AndroidLocalDocumentAdapter.kt"
cp -p "$PROGRESS_FILE" "$BACKUP_ROOT/Progress.md"

replace_block() {
    local source_file="$1"
    local start_marker="$2"
    local end_marker="$3"
    local replacement_file="$4"
    local output_file

    output_file="$(mktemp "$(dirname "$source_file")/.$(basename "$source_file").XXXXXX")"

    awk \
        -v replacement="$replacement_file" \
        -v start="$start_marker" \
        -v finish="$end_marker" '
        $0 == start {
            while ((getline line < replacement) > 0) print line
            close(replacement)
            skipping = 1
            next
        }
        skipping && $0 == finish {
            skipping = 0
        }
        !skipping {
            print
        }
    ' "$source_file" > "$output_file"

    mv -f "$output_file" "$source_file"
}

replace_line() {
    local source_file="$1"
    local target_line="$2"
    local replacement_file="$3"
    local output_file

    output_file="$(mktemp "$(dirname "$source_file")/.$(basename "$source_file").XXXXXX")"

    awk \
        -v replacement="$replacement_file" \
        -v target="$target_line" '
        $0 == target {
            while ((getline line < replacement) > 0) print line
            close(replacement)
            next
        }
        {
            print
        }
    ' "$source_file" > "$output_file"

    mv -f "$output_file" "$source_file"
}

printf 'SESSION_ID=%s\n' "$SESSION_ID"
printf 'GIT_ROOT=%s\n' "$GIT_ROOT"
printf 'SOURCE_ROOT=%s\n' "$SOURCE_ROOT"
printf 'ANDROID_ROOT=%s\n' "$ANDROID_ROOT"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"
printf 'BACKUP_ROOT=%s\n' "$BACKUP_ROOT"

# ============================================================
# MUTATE
# ============================================================

cat > "$TMP_ROOT/begin-write-output.block" <<'KOTLIN'
        val output = try {
            FileOutputStream(staging)
        } catch (failure: Exception) {
            if (staging.exists() && !staging.delete()) {
                failure.addSuppressed(
                    IOException("Không thể xóa staging sau khi mở luồng ghi thất bại.")
                )
            }
            throw failure
        }
KOTLIN

cat > "$TMP_ROOT/write-chunk.block" <<'KOTLIN'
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
            if (writeSessions[sessionId] !== state) {
                throw DocumentProblem(
                    LocalDocumentFailure.INVALID_SESSION,
                    "Phiên ghi đã kết thúc hoặc bị hủy."
                )
            }

            state.output.write(bytes, offset, length)
            state.digest.update(bytes, offset, length)
            state.bytesWritten += length.toLong()

            LocalDocumentResult.Success(
                LocalDocumentWriteProgress(length)
            )
        }
    }

KOTLIN

cat > "$TMP_ROOT/commit-write.block" <<'KOTLIN'
    override suspend fun commitWrite(
        sessionId: String
    ): LocalDocumentResult<LocalDocumentWriteCommit> = onIo {
        val state = writeSessions[sessionId]
            ?: throw DocumentProblem(
                LocalDocumentFailure.INVALID_SESSION,
                "Phiên ghi không tồn tại."
            )

        synchronized(state) {
            if (writeSessions[sessionId] !== state) {
                throw DocumentProblem(
                    LocalDocumentFailure.INVALID_SESSION,
                    "Phiên ghi đã kết thúc hoặc bị hủy."
                )
            }

            var replaced = false

            try {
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

                // Tính revision từ staging trước rename.
                // Sau rename, inode, size và timestamps được giữ nguyên.
                // Không thực hiện thao tác I/O có thể thất bại sau rename.
                val revisionAfter = filesystemRevision(
                    state.staging,
                    currentTarget.canonicalPath
                )

                val commit = LocalDocumentWriteCommit(
                    bytesWritten = state.bytesWritten,
                    revisionAfter = revisionAfter,
                    replacementGuarantee =
                        com.boszm.core.domain.storage.LocalDocumentReplacementGuarantee.ATOMIC_REPLACE,
                    verification =
                        com.boszm.core.domain.storage.LocalDocumentVerification.VERIFIED
                )

                // Same-directory POSIX rename. Không fallback copy/delete.
                Os.rename(
                    state.staging.absolutePath,
                    currentTarget.absolutePath
                )

                replaced = true
                writeSessions.remove(sessionId, state)

                LocalDocumentResult.Success(commit)
            } catch (failure: Exception) {
                if (!replaced) {
                    writeSessions.remove(sessionId, state)

                    var cleanupFailure: String? = null

                    try {
                        state.output.close()
                    } catch (cleanup: Exception) {
                        cleanupFailure = cleanup.message
                            ?: cleanup.javaClass.simpleName
                    }

                    if (
                        state.staging.exists() &&
                        !state.staging.delete()
                    ) {
                        cleanupFailure = listOfNotNull(
                            cleanupFailure,
                            "Không thể xóa staging ${state.staging.absolutePath}"
                        ).joinToString("; ")
                    }

                    if (cleanupFailure != null) {
                        throw DocumentProblem(
                            LocalDocumentFailure.IO_ERROR,
                            "${failure.message ?: "Commit thất bại."} " +
                                "Dọn staging thất bại: $cleanupFailure"
                        )
                    }
                }

                throw failure
            }
        }
    }

KOTLIN

cat > "$TMP_ROOT/abort-write.block" <<'KOTLIN'
    override suspend fun abortWrite(
        sessionId: String
    ): LocalDocumentResult<Unit> = onIo {
        val state = writeSessions[sessionId]
            ?: throw DocumentProblem(
                LocalDocumentFailure.INVALID_SESSION,
                "Phiên ghi không tồn tại."
            )

        synchronized(state) {
            if (!writeSessions.remove(sessionId, state)) {
                throw DocumentProblem(
                    LocalDocumentFailure.INVALID_SESSION,
                    "Phiên ghi đã kết thúc hoặc bị hủy."
                )
            }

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

KOTLIN

cat > "$TMP_ROOT/filesystem-revision.block" <<'KOTLIN'
    private fun filesystemRevision(
        file: File,
        identityPath: String = file.canonicalPath
    ): LocalDocumentRevision {
        val stat = Os.stat(file.absolutePath)

        val fingerprint = listOf(
            identityPath,
            stat.st_dev.toString(),
            stat.st_ino.toString(),
            stat.st_size.toString(),
            stat.st_mtime.toString(),
            stat.st_ctime.toString()
        ).joinToString("|")

        return LocalDocumentRevision.Weak(
            MessageDigest.getInstance("SHA-256")
                .digest(fingerprint.toByteArray(Charsets.UTF_8))
                .toHex()
        )
    }

KOTLIN

replace_line \
    "$SOURCE_FILE" \
    "        val output = FileOutputStream(staging)" \
    "$TMP_ROOT/begin-write-output.block"

replace_block \
    "$SOURCE_FILE" \
    "    override suspend fun writeChunk(" \
    "    override suspend fun commitWrite(" \
    "$TMP_ROOT/write-chunk.block"

replace_block \
    "$SOURCE_FILE" \
    "    override suspend fun commitWrite(" \
    "    override suspend fun abortWrite(" \
    "$TMP_ROOT/commit-write.block"

replace_block \
    "$SOURCE_FILE" \
    "    override suspend fun abortWrite(" \
    "    private fun validateReference(reference: LocalDocumentReference) {" \
    "$TMP_ROOT/abort-write.block"

replace_block \
    "$SOURCE_FILE" \
    "    private fun filesystemRevision(file: File): LocalDocumentRevision {" \
    "    private fun querySafInfo(reference: String): SafInfo {" \
    "$TMP_ROOT/filesystem-revision.block"

printf 'SOURCE_PATCH=APPLIED\n'

BUILD_RESULT="FAIL"
BUILD_EXIT=125

if bash "$SOURCE_ROOT/tools/BoszMbuild" --project "$ANDROID_ROOT" > "$BUILD_LOG" 2>&1; then
    BUILD_RESULT="PASS"
    BUILD_EXIT=0
else
    BUILD_EXIT=$?
fi

printf 'BUILD_RESULT=%s\n' "$BUILD_RESULT"
printf 'BUILD_EXIT=%s\n' "$BUILD_EXIT"
printf 'BUILD_LOG=%s\n' "$BUILD_LOG"

PROGRESS_TMP="$(mktemp "$(dirname "$PROGRESS_FILE")/.Progress.md.XXXXXX")"
cat "$PROGRESS_FILE" > "$PROGRESS_TMP"

cat >> "$PROGRESS_TMP" <<PROGRESS_ENTRY

## $SESSION_ID - LOCAL filesystem write lifecycle and commit semantics

- Continues: 20261229-225645-BOSZM-LOCAL-DOCUMENT-ADAPTER-01.
- Cloud baseline: cee6e44b5c49a33568fb48675f4acb0dafceb635.
- Scope: harden filesystem staging lifecycle, write-session synchronization and commit result construction.
- beginWrite: remove staging if opening its output stream fails.
- writeChunk: reject sessions concurrently ended or aborted before writing.
- commitWrite: serialize against abort/write; check expected weak revision; verify staging checksum; calculate post-rename revision before replacement; perform same-directory POSIX rename as final fallible I/O operation.
- Failed commit before replacement: remove session and attempt staging cleanup; report cleanup failure explicitly.
- abortWrite: synchronize session removal and cleanup against concurrent commit/write.
- Filesystem weak revision: include canonical identity path, device, inode, size, mtime and ctime.
- Revision remains WEAK; this is not an atomic compare-and-swap guarantee and does not prove content identity.
- SAF behavior: unchanged; random access and generic write remain UNSUPPORTED.
- Domain, Application, UI and dependencies: unchanged.
- Build command: bash BoszM/tools/BoszMbuild --project android/.
- Build result: $BUILD_RESULT.
- Build exit: $BUILD_EXIT.
- Build output: $BUILD_LOG.
- Backup: $BACKUP_ROOT.
- Temporary output: $TMP_ROOT.
- CTRL-1 history: artifacts/command-history/$SESSION_ID.md.
- Runtime behavior: NOT VERIFIED.
- Knowledge files and anchor document: content unavailable in assistant context; not claimed as reviewed.
- Updated: $(date -Iseconds).
PROGRESS_ENTRY

mv -f "$PROGRESS_TMP" "$PROGRESS_FILE"

HISTORY_TMP="$(mktemp "$HISTORY_DIR/.$SESSION_ID.XXXXXX")"

{
    cat <<HISTORY_HEADER
# CTRL-1 | $SESSION_ID

- Timestamp: $(date -Iseconds).
- Objective: harden LOCAL filesystem write lifecycle and commit semantics.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: cee6e44b5c49a33568fb48675f4acb0dafceb635.
- Continues: 20261229-225645-BOSZM-LOCAL-DOCUMENT-ADAPTER-01.
- Approved scope: adapter write lifecycle, Progress update, APK build and CTRL-1 history.
- Source changes: beginWrite staging cleanup; writeChunk session synchronization; commitWrite cleanup and precomputed revision; abortWrite synchronization; stronger weak filesystem fingerprint.
- SAF, Domain, Application, UI and dependencies: unchanged.
- Build result: $BUILD_RESULT.
- Build exit: $BUILD_EXIT.
- Build output: $BUILD_LOG.
- Backup: $BACKUP_ROOT.
- Temporary output: $TMP_ROOT.
- Runtime behavior: NOT VERIFIED.
- State: GENERATED until Bosz returns execution output.

## Exact executed payload

HISTORY_HEADER
    printf '%s\n' '```bash'
    printf '%s\n' "$CTRL1_PAYLOAD"
    printf '%s\n' '```'
} > "$HISTORY_TMP"

mv -f "$HISTORY_TMP" "$HISTORY_FILE"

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
printf '%s\n' \
    "$SOURCE_FILE" \
    "$PROGRESS_FILE" \
    "$HISTORY_FILE"

printf '\n===== REPORT: BACKUP =====\n'
printf '%s\n' "$BACKUP_ROOT"

printf '\n===== REPORT: BUILD OUTPUT =====\n'
tail -n 55 "$BUILD_LOG" || true

printf '\n===== REPORT: SHA256 =====\n'
sha256sum \
    "$SOURCE_FILE" \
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

if [ "$BUILD_RESULT" != "PASS" ]; then
    exit "$BUILD_EXIT"
fi
```
