package com.boszm.app.storage

import com.boszm.core.domain.storage.LocalStorageFailure
import com.boszm.core.domain.storage.LocalStorageResult
import com.boszm.core.domain.storage.LocalStorageTextPreview
import java.io.InputStream
import java.nio.ByteBuffer
import java.nio.charset.CodingErrorAction
import java.nio.charset.CharacterCodingException
import java.nio.charset.StandardCharsets

internal fun readUtf8Preview(
    input: InputStream,
    maxBytes: Int
): LocalStorageResult<LocalStorageTextPreview> {
    if (maxBytes !in 1..(1024 * 1024)) {
        return LocalStorageResult.Failure(
            LocalStorageFailure.UNSUPPORTED,
            "Giới hạn xem trước không hợp lệ."
        )
    }

    val buffer = ByteArray(maxBytes + 1)
    var total = 0

    while (total < buffer.size) {
        val count = input.read(buffer, total, buffer.size - total)
        if (count < 0) break
        if (count == 0) continue
        total += count
    }

    val truncated = total > maxBytes
    var length = minOf(total, maxBytes)

    for (index in 0 until length) {
        if (buffer[index] == 0.toByte()) {
            return LocalStorageResult.Failure(
                LocalStorageFailure.UNSUPPORTED,
                "Tệp có dấu hiệu là dữ liệu nhị phân."
            )
        }
    }

    fun decode(size: Int): String =
        StandardCharsets.UTF_8.newDecoder()
            .onMalformedInput(CodingErrorAction.REPORT)
            .onUnmappableCharacter(CodingErrorAction.REPORT)
            .decode(ByteBuffer.wrap(buffer, 0, size))
            .toString()

    val content = try {
        decode(length)
    } catch (_: CharacterCodingException) {
        if (!truncated) {
            return LocalStorageResult.Failure(
                LocalStorageFailure.UNSUPPORTED,
                "Tệp không phải văn bản UTF-8 hợp lệ."
            )
        }

        var recovered: String? = null
        for (trim in 1..3) {
            if (length - trim < 0) break
            try {
                recovered = decode(length - trim)
                length -= trim
                break
            } catch (_: CharacterCodingException) {
                // Only incomplete trailing UTF-8 bytes may be discarded.
            }
        }

        recovered ?: return LocalStorageResult.Failure(
            LocalStorageFailure.UNSUPPORTED,
            "Tệp không phải văn bản UTF-8 hợp lệ."
        )
    }

    return LocalStorageResult.Success(
        LocalStorageTextPreview(
            content = content,
            truncated = truncated,
            bytesRead = length
        )
    )
}
