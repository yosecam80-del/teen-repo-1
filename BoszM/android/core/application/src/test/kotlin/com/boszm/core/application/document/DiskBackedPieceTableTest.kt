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
