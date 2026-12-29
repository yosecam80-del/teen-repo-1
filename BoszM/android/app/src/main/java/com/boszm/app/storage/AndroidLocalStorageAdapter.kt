package com.boszm.app.storage

import android.content.Context
import android.net.Uri
import android.os.Build
import android.os.Environment
import androidx.annotation.RequiresApi
import com.boszm.core.domain.storage.LocalStorageCapability
import com.boszm.core.domain.storage.LocalStorageEntry
import com.boszm.core.domain.storage.LocalStorageFailure
import com.boszm.core.domain.storage.LocalStoragePort
import com.boszm.core.domain.storage.LocalStorageResult
import com.boszm.core.domain.storage.LocalStorageTextPreview
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.io.File
import java.io.FileInputStream
import java.io.IOException
import java.net.URLConnection

class AndroidLocalStorageAdapter(context: Context) : LocalStoragePort {

    private val appContext = context.applicationContext
    private val saf = AndroidSafLocalStorageAdapter(appContext)

    fun hasAllFilesAccess(): Boolean =
        Build.VERSION.SDK_INT >= Build.VERSION_CODES.R &&
            Environment.isExternalStorageManager()

    override suspend fun currentRoot(): LocalStorageResult<LocalStorageEntry?> {
        return if (hasAllFilesAccess()) {
            LocalStorageResult.Success(volumesRootEntry())
        } else {
            saf.currentRoot()
        }
    }

    override suspend fun connect(
        treeUri: String,
        persistableGrant: Boolean,
        canRead: Boolean,
        canWrite: Boolean
    ): LocalStorageResult<LocalStorageEntry> =
        saf.connect(treeUri, persistableGrant, canRead, canWrite)

    override suspend fun listChildren(
        parentReference: String
    ): LocalStorageResult<List<LocalStorageEntry>> {
        if (parentReference == ROOT_REFERENCE) {
            return listSharedVolumes()
        }

        val uri = Uri.parse(parentReference)
        return if (uri.scheme == "file") {
            listFileChildren(uri)
        } else {
            saf.listChildren(parentReference)
        }
    }

    override suspend fun readTextPreview(
        reference: String,
        maxBytes: Int
    ): LocalStorageResult<LocalStorageTextPreview> =
        withContext(Dispatchers.IO) {
            try {
                val uri = Uri.parse(reference)
                if (uri.scheme != "file") {
                    return@withContext saf.readTextPreview(reference, maxBytes)
                }

                if (!hasAllFilesAccess()) {
                    return@withContext LocalStorageResult.Failure(
                        LocalStorageFailure.PERMISSION_REVOKED,
                        "Quyền All files access đã bị thu hồi."
                    )
                }

                val rawPath = uri.path
                    ?: return@withContext LocalStorageResult.Failure(
                        LocalStorageFailure.INVALID_REFERENCE,
                        "Địa chỉ tệp không có đường dẫn."
                    )

                val file = File(rawPath).canonicalFile
                val volume = availableRoots().firstOrNull {
                    isWithin(file, it)
                } ?: return@withContext LocalStorageResult.Failure(
                    LocalStorageFailure.INVALID_REFERENCE,
                    "Tệp không thuộc volume LOCAL được cấp quyền."
                )

                if (!file.exists()) {
                    return@withContext LocalStorageResult.Failure(
                        LocalStorageFailure.NOT_FOUND,
                        "Tệp không còn tồn tại."
                    )
                }

                if (!Environment.isExternalStorageManager(file)) {
                    return@withContext LocalStorageResult.Failure(
                        LocalStorageFailure.ACCESS_DENIED,
                        "Android không cấp quyền đọc vị trí này."
                    )
                }

                if (!file.isFile) {
                    return@withContext LocalStorageResult.Failure(
                        LocalStorageFailure.UNSUPPORTED,
                        "Chỉ hỗ trợ xem trước tệp, không hỗ trợ thư mục."
                    )
                }

                if (!file.canRead()) {
                    return@withContext LocalStorageResult.Failure(
                        LocalStorageFailure.ACCESS_DENIED,
                        "Không thể đọc tệp."
                    )
                }

                if (!isWithin(file, volume)) {
                    return@withContext LocalStorageResult.Failure(
                        LocalStorageFailure.INVALID_REFERENCE,
                        "Địa chỉ tệp nằm ngoài volume được cấp quyền."
                    )
                }

                FileInputStream(file).use {
                    readUtf8Preview(it, maxBytes)
                }
            } catch (e: SecurityException) {
                LocalStorageResult.Failure(
                    LocalStorageFailure.ACCESS_DENIED,
                    e.message
                )
            } catch (e: java.io.FileNotFoundException) {
                LocalStorageResult.Failure(
                    LocalStorageFailure.NOT_FOUND,
                    e.message
                )
            } catch (e: IOException) {
                LocalStorageResult.Failure(
                    LocalStorageFailure.IO_ERROR,
                    e.message
                )
            } catch (e: Exception) {
                LocalStorageResult.Failure(
                    LocalStorageFailure.PROVIDER_UNAVAILABLE,
                    e.message
                )
            }
        }

    private fun volumesRootEntry() = LocalStorageEntry(
        reference = ROOT_REFERENCE,
        parentReference = null,
        displayName = "Bộ nhớ thiết bị",
        mimeType = DIRECTORY_MIME,
        isDirectory = true,
        sizeBytes = null,
        lastModifiedEpochMillis = null,
        capabilities = setOf(
            LocalStorageCapability.READ,
            LocalStorageCapability.LIST,
            LocalStorageCapability.METADATA
        )
    )

    private suspend fun listSharedVolumes():
        LocalStorageResult<List<LocalStorageEntry>> =
        withContext(Dispatchers.IO) {
            try {
                if (!hasAllFilesAccess()) {
                    return@withContext LocalStorageResult.Failure(
                        LocalStorageFailure.PERMISSION_REVOKED,
                        "Quyền All files access đã bị thu hồi."
                    )
                }

                val roots = availableRoots()
                LocalStorageResult.Success(
                    roots.map { root ->
                        val primary = root.canonicalFile ==
                            Environment.getExternalStorageDirectory().canonicalFile

                        fileEntry(
                            file = root,
                            parentReference = ROOT_REFERENCE,
                            parentDirectory = null,
                            displayName = if (primary) {
                                "Bộ nhớ trong"
                            } else {
                                "Thẻ nhớ / USB · ${root.name}"
                            }
                        )
                    }
                )
            } catch (e: SecurityException) {
                LocalStorageResult.Failure(
                    LocalStorageFailure.ACCESS_DENIED,
                    e.message
                )
            } catch (e: IOException) {
                LocalStorageResult.Failure(
                    LocalStorageFailure.IO_ERROR,
                    e.message
                )
            } catch (e: Exception) {
                LocalStorageResult.Failure(
                    LocalStorageFailure.PROVIDER_UNAVAILABLE,
                    e.message
                )
            }
        }

    private suspend fun listFileChildren(
        uri: Uri
    ): LocalStorageResult<List<LocalStorageEntry>> =
        withContext(Dispatchers.IO) {
            try {
                if (!hasAllFilesAccess()) {
                    return@withContext LocalStorageResult.Failure(
                        LocalStorageFailure.PERMISSION_REVOKED,
                        "Quyền All files access đã bị thu hồi."
                    )
                }

                val rawPath = uri.path
                    ?: return@withContext LocalStorageResult.Failure(
                        LocalStorageFailure.INVALID_REFERENCE,
                        "Địa chỉ tệp không có đường dẫn."
                    )

                val parent = File(rawPath).canonicalFile
                if (!parent.exists()) {
                    return@withContext LocalStorageResult.Failure(
                        LocalStorageFailure.NOT_FOUND,
                        "Thư mục không còn tồn tại."
                    )
                }

                val volume = availableRoots().firstOrNull {
                    isWithin(parent, it)
                } ?: return@withContext LocalStorageResult.Failure(
                    LocalStorageFailure.INVALID_REFERENCE,
                    "Tài nguyên không thuộc volume LOCAL đang được cấp quyền."
                )

                if (!Environment.isExternalStorageManager(parent)) {
                    return@withContext LocalStorageResult.Failure(
                        LocalStorageFailure.ACCESS_DENIED,
                        "Android không cấp quyền cho vị trí này."
                    )
                }

                if (!parent.isDirectory) {
                    return@withContext LocalStorageResult.Failure(
                        LocalStorageFailure.UNSUPPORTED,
                        "Tài nguyên không phải thư mục."
                    )
                }

                if (!parent.canRead()) {
                    return@withContext LocalStorageResult.Failure(
                        LocalStorageFailure.ACCESS_DENIED,
                        "Không thể đọc thư mục."
                    )
                }

                val children = parent.listFiles()
                    ?: return@withContext LocalStorageResult.Failure(
                        LocalStorageFailure.PROVIDER_UNAVAILABLE,
                        "Không thể lấy danh sách thư mục."
                    )

                val entries = children.mapNotNull { child ->
                    val canonical = child.canonicalFile
                    if (isWithin(canonical, volume)) {
                        fileEntry(
                            file = canonical,
                            parentReference = Uri.fromFile(parent).toString(),
                            parentDirectory = parent
                        )
                    } else {
                        null
                    }
                }

                LocalStorageResult.Success(entries)
            } catch (e: SecurityException) {
                LocalStorageResult.Failure(
                    LocalStorageFailure.ACCESS_DENIED,
                    e.message
                )
            } catch (e: IOException) {
                LocalStorageResult.Failure(
                    LocalStorageFailure.IO_ERROR,
                    e.message
                )
            } catch (e: Exception) {
                LocalStorageResult.Failure(
                    LocalStorageFailure.PROVIDER_UNAVAILABLE,
                    e.message
                )
            }
        }

    @RequiresApi(Build.VERSION_CODES.R)
    private fun availableRoots(): List<File> {
        val candidates = mutableListOf<File>()
        candidates += Environment.getExternalStorageDirectory()

        Environment.getStorageDirectory().listFiles()?.forEach { candidate ->
            if (
                candidate.name != "emulated" &&
                candidate.name != "self" &&
                candidate.isDirectory
            ) {
                candidates += candidate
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
                Environment.isExternalStorageManager(root)
            ) {
                root
            } else {
                null
            }
        }.distinctBy { it.path }.sortedBy {
            if (
                it == Environment.getExternalStorageDirectory().canonicalFile
            ) 0 else 1
        }
    }

    private fun isWithin(file: File, root: File): Boolean {
        val path = file.canonicalPath
        val rootPath = root.canonicalPath
        return path == rootPath ||
            path.startsWith(rootPath + File.separator)
    }

    private fun fileEntry(
        file: File,
        parentReference: String?,
        parentDirectory: File?,
        displayName: String = file.name
    ): LocalStorageEntry {
        val directory = file.isDirectory
        val readable = file.canRead()
        val writable = file.canWrite()
        val parentWritable = parentDirectory?.canWrite() == true

        val capabilities = buildSet {
            if (readable) add(LocalStorageCapability.READ)
            add(LocalStorageCapability.METADATA)

            if (directory && readable) add(LocalStorageCapability.LIST)
            if (directory && writable) add(LocalStorageCapability.CREATE)
            if (!directory && writable) add(LocalStorageCapability.WRITE)

            if (parentWritable) {
                add(LocalStorageCapability.RENAME)
                add(LocalStorageCapability.DELETE)
                if (readable) {
                    add(LocalStorageCapability.COPY)
                    add(LocalStorageCapability.MOVE)
                }
            }
        }

        val mimeType = if (directory) {
            DIRECTORY_MIME
        } else {
            URLConnection.guessContentTypeFromName(file.name)
                ?: "application/octet-stream"
        }

        return LocalStorageEntry(
            reference = Uri.fromFile(file).toString(),
            parentReference = parentReference,
            displayName = displayName,
            mimeType = mimeType,
            isDirectory = directory,
            sizeBytes = if (file.isFile) file.length() else null,
            lastModifiedEpochMillis = file.lastModified().takeIf { it > 0L },
            capabilities = capabilities
        )
    }

    private companion object {
        const val ROOT_REFERENCE = "boszm-local://volumes"
        const val DIRECTORY_MIME = "vnd.android.document/directory"
    }
}
