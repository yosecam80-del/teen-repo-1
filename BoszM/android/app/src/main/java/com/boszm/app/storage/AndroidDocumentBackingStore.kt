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
            val startPosition = output.length()
            output.seek(startPosition)
            output.write(bytes, offset, length)
            output.fd.sync()
            startPosition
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
