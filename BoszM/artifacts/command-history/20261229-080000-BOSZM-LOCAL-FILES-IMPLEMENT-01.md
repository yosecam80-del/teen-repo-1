# Command History: 20261229-080000-BOSZM-LOCAL-FILES-IMPLEMENT-01

- Session: 20261229-080000-BOSZM-LOCAL-FILES-IMPLEMENT-01
- Generated: 2026-12-29T07:33:59+07:00
- Objective: Implement first vertical slice of Tệp LOCAL using Android SAF.
- Cloud baseline: 45ccb0c0c871d3cdb30b5f515300e0af4dd069b2
- Local baseline: 45ccb0c0c871d3cdb30b5f515300e0af4dd069b2
- Scope: Domain, Application, Android SAF adapter, Presentation, Gradle, Progress.
- Provider: ACTION_OPEN_DOCUMENT_TREE.
- Access: User-selected subtree only; persistable read grant, optional write grant.
- Excluded: CRUD, copy, move, file opening, MediaStore, TERMUX.
- Build: :app:assembleDebug.
- Install: NOT REQUESTED.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261229-080000-BOSZM-LOCAL-FILES-IMPLEMENT-01
- Temp: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-080000-BOSZM-LOCAL-FILES-IMPLEMENT-01
- Execution status: PASS; build exit: 0; install: NOT_REQUESTED.
- Exact executable payload follows.

```bash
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

# ==================== SETUP ====================
GIT_ROOT="$(realpath "$(git -C "$HOME/teen-repo-1" rev-parse --show-toplevel)")"
SOURCE_ROOT="$(realpath "$GIT_ROOT/BoszM")"
PROJECT_DIR="$(realpath "$SOURCE_ROOT/android")"
RUNNER="$(realpath "$SOURCE_ROOT/tools/BoszMbuild")"

SESSION="20261229-080000-BOSZM-LOCAL-FILES-IMPLEMENT-01"
CLOUD_BASELINE="45ccb0c0c871d3cdb30b5f515300e0af4dd069b2"
LOCAL_BASELINE="$(git -C "$GIT_ROOT" rev-parse HEAD)"

PROGRESS="$SOURCE_ROOT/Progress.md"
HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"
HISTORY="$HISTORY_DIR/$SESSION.md"
BACKUP_ROOT="$HOME/None/backup/BoszM/$SESSION"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION"

mkdir -p "$HISTORY_DIR" "$BACKUP_ROOT" "$TMP_ROOT"

# ==================== MUTATE ====================
{
cat <<META
# Command History: $SESSION

- Session: $SESSION
- Generated: $(date -Iseconds)
- Objective: Implement first vertical slice of Tệp LOCAL using Android SAF.
- Cloud baseline: $CLOUD_BASELINE
- Local baseline: $LOCAL_BASELINE
- Scope: Domain, Application, Android SAF adapter, Presentation, Gradle, Progress.
- Provider: ACTION_OPEN_DOCUMENT_TREE.
- Access: User-selected subtree only; persistable read grant, optional write grant.
- Excluded: CRUD, copy, move, file opening, MediaStore, TERMUX.
- Build: :app:assembleDebug.
- Install: NOT REQUESTED.
- Backup: $BACKUP_ROOT
- Temp: $TMP_ROOT
- Execution status: RUNNING.
- Exact executable payload follows.

\`\`\`bash
META
cat "$0"
printf '\n%s\n' '```'
} > "$TMP_ROOT/history.new"
mv -f "$TMP_ROOT/history.new" "$HISTORY"

python3 - "$SOURCE_ROOT" "$TMP_ROOT" "$SESSION" "$CLOUD_BASELINE" "$LOCAL_BASELINE" <<'PY'
import os
import sys
import tempfile
from pathlib import Path

root = Path(sys.argv[1])
tmp_root = Path(sys.argv[2])
session = sys.argv[3]
cloud_baseline = sys.argv[4]
local_baseline = sys.argv[5]

def atomic_write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".new",
        dir=str(path.parent)
    )
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
        f.write(content)
        f.flush()
        os.fsync(f.fileno())
    os.replace(name, path)

files = {}

files["android/core/domain/src/main/kotlin/com/boszm/core/domain/storage/LocalStoragePort.kt"] = r'''
package com.boszm.core.domain.storage

enum class LocalStorageCapability {
    LIST,
    READ,
    CREATE,
    WRITE,
    RENAME,
    DELETE,
    COPY,
    MOVE,
    METADATA
}

enum class LocalStorageFailure {
    ACCESS_DENIED,
    PERMISSION_REVOKED,
    NOT_FOUND,
    UNSUPPORTED,
    PROVIDER_UNAVAILABLE,
    INVALID_REFERENCE,
    IO_ERROR
}

data class LocalStorageEntry(
    val reference: String,
    val parentReference: String?,
    val displayName: String,
    val mimeType: String?,
    val isDirectory: Boolean,
    val sizeBytes: Long?,
    val lastModifiedEpochMillis: Long?,
    val capabilities: Set<LocalStorageCapability>
)

sealed interface LocalStorageResult<out T> {
    data class Success<T>(val value: T) : LocalStorageResult<T>
    data class Failure(
        val reason: LocalStorageFailure,
        val detail: String? = null
    ) : LocalStorageResult<Nothing>
}

interface LocalStoragePort {
    suspend fun currentRoot(): LocalStorageResult<LocalStorageEntry?>

    suspend fun connect(
        treeUri: String,
        persistableGrant: Boolean,
        canRead: Boolean,
        canWrite: Boolean
    ): LocalStorageResult<LocalStorageEntry>

    suspend fun listChildren(
        parentReference: String
    ): LocalStorageResult<List<LocalStorageEntry>>
}
'''.lstrip()

files["android/core/application/src/main/kotlin/com/boszm/core/application/storage/LocalStorageUseCases.kt"] = r'''
package com.boszm.core.application.storage

import com.boszm.core.domain.storage.LocalStorageEntry
import com.boszm.core.domain.storage.LocalStoragePort
import com.boszm.core.domain.storage.LocalStorageResult

class GetLocalStorageRoot(
    private val storage: LocalStoragePort
) {
    suspend operator fun invoke(): LocalStorageResult<LocalStorageEntry?> =
        storage.currentRoot()
}

class ConnectLocalStorage(
    private val storage: LocalStoragePort
) {
    suspend operator fun invoke(
        treeUri: String,
        persistableGrant: Boolean,
        canRead: Boolean,
        canWrite: Boolean
    ): LocalStorageResult<LocalStorageEntry> =
        storage.connect(treeUri, persistableGrant, canRead, canWrite)
}

class ListLocalStorageChildren(
    private val storage: LocalStoragePort
) {
    suspend operator fun invoke(
        parentReference: String
    ) = storage.listChildren(parentReference)
}
'''.lstrip()

files["android/app/src/main/java/com/boszm/app/storage/AndroidSafLocalStorageAdapter.kt"] = r'''
package com.boszm.app.storage

import android.content.Context
import android.content.Intent
import android.net.Uri
import android.provider.DocumentsContract
import android.database.Cursor
import com.boszm.core.domain.storage.LocalStorageCapability
import com.boszm.core.domain.storage.LocalStorageEntry
import com.boszm.core.domain.storage.LocalStorageFailure
import com.boszm.core.domain.storage.LocalStoragePort
import com.boszm.core.domain.storage.LocalStorageResult
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.io.FileNotFoundException
import java.io.IOException

class AndroidSafLocalStorageAdapter(context: Context) : LocalStoragePort {

    private val appContext = context.applicationContext
    private val resolver = appContext.contentResolver
    private val preferences = appContext.getSharedPreferences(
        "boszm_local_storage",
        Context.MODE_PRIVATE
    )

    private val projection = arrayOf(
        DocumentsContract.Document.COLUMN_DOCUMENT_ID,
        DocumentsContract.Document.COLUMN_DISPLAY_NAME,
        DocumentsContract.Document.COLUMN_MIME_TYPE,
        DocumentsContract.Document.COLUMN_SIZE,
        DocumentsContract.Document.COLUMN_LAST_MODIFIED,
        DocumentsContract.Document.COLUMN_FLAGS
    )

    override suspend fun currentRoot(): LocalStorageResult<LocalStorageEntry?> =
        onIo {
            val raw = preferences.getString(KEY_TREE_URI, null)
                ?: return@onIo LocalStorageResult.Success<LocalStorageEntry?>(null)

            val treeUri = Uri.parse(raw)
            if (!hasReadGrant(treeUri)) {
                return@onIo LocalStorageResult.Failure(
                    LocalStorageFailure.PERMISSION_REVOKED,
                    "Quyền truy cập thư mục đã mất hoặc bị thu hồi."
                )
            }

            val documentId = DocumentsContract.getTreeDocumentId(treeUri)
            when (val result = queryEntry(treeUri, documentId, null)) {
                is LocalStorageResult.Success ->
                    LocalStorageResult.Success<LocalStorageEntry?>(result.value)
                is LocalStorageResult.Failure -> result
            }
        }

    override suspend fun connect(
        treeUri: String,
        persistableGrant: Boolean,
        canRead: Boolean,
        canWrite: Boolean
    ): LocalStorageResult<LocalStorageEntry> = onIo {
        val uri = Uri.parse(treeUri)

        if (uri.scheme != "content" || !DocumentsContract.isTreeUri(uri)) {
            return@onIo LocalStorageResult.Failure(
                LocalStorageFailure.INVALID_REFERENCE,
                "Địa chỉ thư mục SAF không hợp lệ."
            )
        }

        if (!persistableGrant || !canRead) {
            return@onIo LocalStorageResult.Failure(
                LocalStorageFailure.ACCESS_DENIED,
                "Nguồn không cấp quyền đọc lâu dài."
            )
        }

        var grantFlags = Intent.FLAG_GRANT_READ_URI_PERMISSION
        if (canWrite) {
            grantFlags = grantFlags or Intent.FLAG_GRANT_WRITE_URI_PERMISSION
        }

        resolver.takePersistableUriPermission(uri, grantFlags)

        val rootId = DocumentsContract.getTreeDocumentId(uri)
        when (val result = queryEntry(uri, rootId, null)) {
            is LocalStorageResult.Success -> {
                preferences.edit().putString(KEY_TREE_URI, uri.toString()).apply()
                result
            }
            is LocalStorageResult.Failure -> result
        }
    }

    override suspend fun listChildren(
        parentReference: String
    ): LocalStorageResult<List<LocalStorageEntry>> = onIo {
        val raw = preferences.getString(KEY_TREE_URI, null)
            ?: return@onIo LocalStorageResult.Failure(
                LocalStorageFailure.PERMISSION_REVOKED,
                "Chưa kết nối nguồn LOCAL."
            )

        val treeUri = Uri.parse(raw)
        if (!hasReadGrant(treeUri)) {
            return@onIo LocalStorageResult.Failure(
                LocalStorageFailure.PERMISSION_REVOKED,
                "Quyền truy cập đã bị thu hồi."
            )
        }

        val parentUri = Uri.parse(parentReference)
        if (
            !DocumentsContract.isTreeUri(parentUri) ||
            parentUri.authority != treeUri.authority ||
            DocumentsContract.getTreeDocumentId(parentUri) !=
                DocumentsContract.getTreeDocumentId(treeUri)
        ) {
            return@onIo LocalStorageResult.Failure(
                LocalStorageFailure.INVALID_REFERENCE,
                "Tài nguyên không thuộc cây thư mục LOCAL đang kết nối."
            )
        }

        val parentId = DocumentsContract.getDocumentId(parentUri)
        val childrenUri = DocumentsContract.buildChildDocumentsUriUsingTree(
            treeUri,
            parentId
        )

        val cursor = resolver.query(childrenUri, projection, null, null, null)
            ?: return@onIo LocalStorageResult.Failure(
                LocalStorageFailure.PROVIDER_UNAVAILABLE,
                "Provider không trả về danh sách."
            )

        cursor.use {
            val entries = mutableListOf<LocalStorageEntry>()
            while (it.moveToNext()) {
                entries += mapEntry(treeUri, parentUri.toString(), it)
            }
            LocalStorageResult.Success(entries)
        }
    }

    private fun hasReadGrant(uri: Uri): Boolean =
        resolver.persistedUriPermissions.any {
            it.uri == uri && it.isReadPermission
        }

    private fun queryEntry(
        treeUri: Uri,
        documentId: String,
        parentReference: String?
    ): LocalStorageResult<LocalStorageEntry> {
        val documentUri = DocumentsContract.buildDocumentUriUsingTree(
            treeUri,
            documentId
        )
        val cursor = resolver.query(documentUri, projection, null, null, null)
            ?: return LocalStorageResult.Failure(
                LocalStorageFailure.PROVIDER_UNAVAILABLE,
                "Provider không trả về metadata."
            )

        cursor.use {
            if (!it.moveToFirst()) {
                return LocalStorageResult.Failure(
                    LocalStorageFailure.NOT_FOUND,
                    "Thư mục không còn tồn tại."
                )
            }
            return LocalStorageResult.Success(
                mapEntry(treeUri, parentReference, it)
            )
        }
    }

    private fun mapEntry(
        treeUri: Uri,
        parentReference: String?,
        cursor: Cursor
    ): LocalStorageEntry {
        val documentId = cursor.getString(
            cursor.getColumnIndexOrThrow(
                DocumentsContract.Document.COLUMN_DOCUMENT_ID
            )
        )
        val displayName = cursor.getString(
            cursor.getColumnIndexOrThrow(
                DocumentsContract.Document.COLUMN_DISPLAY_NAME
            )
        ) ?: "Không có tên"

        val mimeType = cursor.getString(
            cursor.getColumnIndexOrThrow(
                DocumentsContract.Document.COLUMN_MIME_TYPE
            )
        )
        val flagsIndex = cursor.getColumnIndex(
            DocumentsContract.Document.COLUMN_FLAGS
        )
        val flags = if (flagsIndex >= 0 && !cursor.isNull(flagsIndex)) {
            cursor.getInt(flagsIndex)
        } else {
            0
        }

        val isDirectory =
            mimeType == DocumentsContract.Document.MIME_TYPE_DIR

        val capabilities = buildSet {
            add(LocalStorageCapability.READ)
            add(LocalStorageCapability.METADATA)
            if (isDirectory) add(LocalStorageCapability.LIST)
            if (
                isDirectory &&
                flags and DocumentsContract.Document.FLAG_DIR_SUPPORTS_CREATE != 0
            ) add(LocalStorageCapability.CREATE)
            if (
                flags and DocumentsContract.Document.FLAG_SUPPORTS_WRITE != 0
            ) add(LocalStorageCapability.WRITE)
            if (
                flags and DocumentsContract.Document.FLAG_SUPPORTS_RENAME != 0
            ) add(LocalStorageCapability.RENAME)
            if (
                flags and DocumentsContract.Document.FLAG_SUPPORTS_DELETE != 0
            ) add(LocalStorageCapability.DELETE)
            if (
                flags and DocumentsContract.Document.FLAG_SUPPORTS_COPY != 0
            ) add(LocalStorageCapability.COPY)
            if (
                flags and DocumentsContract.Document.FLAG_SUPPORTS_MOVE != 0
            ) add(LocalStorageCapability.MOVE)
        }

        val sizeIndex = cursor.getColumnIndex(
            DocumentsContract.Document.COLUMN_SIZE
        )
        val size = if (sizeIndex >= 0 && !cursor.isNull(sizeIndex)) {
            cursor.getLong(sizeIndex)
        } else {
            null
        }

        val modifiedIndex = cursor.getColumnIndex(
            DocumentsContract.Document.COLUMN_LAST_MODIFIED
        )
        val modified = if (
            modifiedIndex >= 0 && !cursor.isNull(modifiedIndex)
        ) {
            cursor.getLong(modifiedIndex)
        } else {
            null
        }

        val reference = DocumentsContract.buildDocumentUriUsingTree(
            treeUri,
            documentId
        ).toString()

        return LocalStorageEntry(
            reference = reference,
            parentReference = parentReference,
            displayName = displayName,
            mimeType = mimeType,
            isDirectory = isDirectory,
            sizeBytes = size,
            lastModifiedEpochMillis = modified,
            capabilities = capabilities
        )
    }

    private suspend fun <T> onIo(
        block: () -> LocalStorageResult<T>
    ): LocalStorageResult<T> = withContext(Dispatchers.IO) {
        try {
            block()
        } catch (e: SecurityException) {
            LocalStorageResult.Failure(
                LocalStorageFailure.ACCESS_DENIED,
                e.message
            )
        } catch (e: FileNotFoundException) {
            LocalStorageResult.Failure(
                LocalStorageFailure.NOT_FOUND,
                e.message
            )
        } catch (e: UnsupportedOperationException) {
            LocalStorageResult.Failure(
                LocalStorageFailure.UNSUPPORTED,
                e.message
            )
        } catch (e: IllegalArgumentException) {
            LocalStorageResult.Failure(
                LocalStorageFailure.INVALID_REFERENCE,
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

    private companion object {
        const val KEY_TREE_URI = "selected_tree_uri"
    }
}
'''.lstrip()

files["android/app/src/main/java/com/boszm/app/LocalFilesRoute.kt"] = r'''
package com.boszm.app

import android.app.Activity
import android.content.Intent
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.boszm.app.storage.AndroidSafLocalStorageAdapter
import com.boszm.core.application.storage.ConnectLocalStorage
import com.boszm.core.application.storage.GetLocalStorageRoot
import com.boszm.core.application.storage.ListLocalStorageChildren
import com.boszm.core.domain.storage.LocalStorageEntry
import com.boszm.core.domain.storage.LocalStorageFailure
import com.boszm.core.domain.storage.LocalStorageResult
import kotlinx.coroutines.launch

private val LocalBackground = Color(0xFF050607)
private val LocalSurface = Color(0xFF111619)
private val LocalBorder = Color(0xFF26332E)
private val LocalGreen = Color(0xFF8BE28B)
private val LocalGold = Color(0xFFE0C36B)
private val LocalMuted = Color(0xFF9AA6A0)

@Composable
fun LocalFilesRoute(onBack: () -> Unit) {
    val context = LocalContext.current.applicationContext
    val adapter = remember(context) { AndroidSafLocalStorageAdapter(context) }
    val getRoot = remember(adapter) { GetLocalStorageRoot(adapter) }
    val connect = remember(adapter) { ConnectLocalStorage(adapter) }
    val listChildren = remember(adapter) { ListLocalStorageChildren(adapter) }
    val scope = rememberCoroutineScope()

    var stack by remember { mutableStateOf<List<LocalStorageEntry>>(emptyList()) }
    var entries by remember { mutableStateOf<List<LocalStorageEntry>>(emptyList()) }
    var loading by remember { mutableStateOf(true) }
    var failure by remember { mutableStateOf<LocalStorageFailure?>(null) }

    suspend fun loadChildren(parent: LocalStorageEntry) {
        loading = true
        failure = null
        when (val result = listChildren(parent.reference)) {
            is LocalStorageResult.Success -> entries = result.value
            is LocalStorageResult.Failure -> {
                failure = result.reason
                entries = emptyList()
                if (result.reason == LocalStorageFailure.PERMISSION_REVOKED) {
                    stack = emptyList()
                }
            }
        }
        loading = false
    }

    suspend fun loadRoot() {
        loading = true
        failure = null
        when (val result = getRoot()) {
            is LocalStorageResult.Success -> {
                val root = result.value
                if (root == null) {
                    stack = emptyList()
                    entries = emptyList()
                    loading = false
                } else {
                    stack = listOf(root)
                    loadChildren(root)
                }
            }
            is LocalStorageResult.Failure -> {
                stack = emptyList()
                entries = emptyList()
                failure = result.reason
                loading = false
            }
        }
    }

    val picker = rememberLauncherForActivityResult(
        ActivityResultContracts.StartActivityForResult()
    ) { result ->
        val data = result.data
        val uri = data?.data
        if (result.resultCode == Activity.RESULT_OK && uri != null) {
            val flags = data.flags
            scope.launch {
                loading = true
                failure = null
                when (
                    val connected = connect(
                        uri.toString(),
                        flags and Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION != 0,
                        flags and Intent.FLAG_GRANT_READ_URI_PERMISSION != 0,
                        flags and Intent.FLAG_GRANT_WRITE_URI_PERMISSION != 0
                    )
                ) {
                    is LocalStorageResult.Success -> {
                        stack = listOf(connected.value)
                        loadChildren(connected.value)
                    }
                    is LocalStorageResult.Failure -> {
                        failure = connected.reason
                        loading = false
                    }
                }
            }
        }
    }

    fun chooseLocation() {
        val intent = Intent(Intent.ACTION_OPEN_DOCUMENT_TREE).apply {
            addFlags(
                Intent.FLAG_GRANT_READ_URI_PERMISSION or
                    Intent.FLAG_GRANT_WRITE_URI_PERMISSION or
                    Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION or
                    Intent.FLAG_GRANT_PREFIX_URI_PERMISSION
            )
        }
        picker.launch(intent)
    }

    fun goBack() {
        if (stack.size > 1) {
            val nextStack = stack.dropLast(1)
            stack = nextStack
            scope.launch { loadChildren(nextStack.last()) }
        } else {
            onBack()
        }
    }

    BackHandler(enabled = stack.size > 1) {
        goBack()
    }

    LaunchedEffect(Unit) {
        loadRoot()
    }

    Surface(
        modifier = Modifier.fillMaxSize(),
        color = LocalBackground
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(horizontal = 20.dp, vertical = 18.dp),
            verticalArrangement = Arrangement.spacedBy(18.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "‹  Quay lại",
                    color = LocalGreen,
                    modifier = Modifier.clickable { goBack() }
                )
                Spacer(modifier = Modifier.weight(1f))
                Text(
                    text = "TỆP LOCAL",
                    color = Color.White,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 1.5.sp
                )
                Spacer(modifier = Modifier.weight(1f))
                Text(
                    text = "↻",
                    color = LocalGreen,
                    fontSize = 22.sp,
                    modifier = Modifier.clickable {
                        scope.launch {
                            stack.lastOrNull()?.let { loadChildren(it) } ?: loadRoot()
                        }
                    }
                )
            }

            Card(
                colors = CardDefaults.cardColors(containerColor = LocalSurface),
                shape = RoundedCornerShape(18.dp),
                border = CardDefaults.outlinedCardBorder().copy(
                    brush = androidx.compose.ui.graphics.SolidColor(LocalBorder)
                )
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(18.dp),
                    verticalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text("◈", color = LocalGreen, fontSize = 24.sp)
                        Column(
                            modifier = Modifier.padding(start = 12.dp),
                            verticalArrangement = Arrangement.spacedBy(2.dp)
                        ) {
                            Text(
                                "NGUỒN LƯU TRỮ LOCAL",
                                color = Color.White,
                                fontWeight = FontWeight.SemiBold,
                                letterSpacing = 0.8.sp
                            )
                            Text(
                                if (stack.isNotEmpty()) "Đã kết nối" else "Chưa kết nối",
                                color = if (stack.isNotEmpty()) LocalGreen else LocalGold,
                                fontSize = 12.sp
                            )
                        }
                    }

                    if (stack.isNotEmpty()) {
                        Text(
                            stack.first().displayName,
                            color = LocalMuted,
                            fontSize = 12.sp
                        )
                    } else {
                        Text(
                            "Chọn một thư mục mà BoszM được phép truy cập. Ứng dụng chỉ duyệt bên trong vị trí đã chọn.",
                            color = LocalMuted,
                            fontSize = 12.sp
                        )
                    }

                    Surface(
                        color = Color(0xFF183025),
                        shape = RoundedCornerShape(12.dp),
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable { chooseLocation() }
                    ) {
                        Text(
                            if (stack.isEmpty()) "＋  CHỌN VỊ TRÍ LƯU TRỮ"
                            else "↻  ĐỔI VỊ TRÍ LƯU TRỮ",
                            color = LocalGreen,
                            fontWeight = FontWeight.SemiBold,
                            modifier = Modifier.padding(15.dp)
                        )
                    }
                }
            }

            if (stack.isNotEmpty()) {
                Column(verticalArrangement = Arrangement.spacedBy(7.dp)) {
                    Text(
                        "VỊ TRÍ ĐANG DUYỆT",
                        color = LocalMuted,
                        fontSize = 10.sp,
                        letterSpacing = 1.2.sp
                    )
                    Text(
                        stack.joinToString("  /  ") { it.displayName },
                        color = Color.White,
                        fontSize = 14.sp,
                        fontWeight = FontWeight.Medium
                    )
                }

                Text(
                    "NỘI DUNG",
                    color = LocalGreen,
                    fontSize = 11.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 1.4.sp
                )

                when {
                    loading -> Text("Đang đọc nội dung…", color = LocalMuted)
                    failure != null -> {
                        Card(
                            colors = CardDefaults.cardColors(containerColor = LocalSurface),
                            shape = RoundedCornerShape(14.dp)
                        ) {
                            Column(
                                modifier = Modifier.padding(16.dp),
                                verticalArrangement = Arrangement.spacedBy(8.dp)
                            ) {
                                Text(
                                    failureMessage(failure!!),
                                    color = Color(0xFFE6B86A)
                                )
                                Text(
                                    "Thử kết nối lại vị trí lưu trữ.",
                                    color = LocalMuted,
                                    fontSize = 12.sp
                                )
                            }
                        }
                    }
                    entries.isEmpty() -> Text(
                        "Thư mục này chưa có nội dung.",
                        color = LocalMuted
                    )
                    else -> {
                        val sorted = entries.sortedWith(
                            compareByDescending<LocalStorageEntry> { it.isDirectory }
                                .thenBy { it.displayName.lowercase() }
                        )
                        sorted.forEach { entry ->
                            Row(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .clickable(enabled = entry.isDirectory) {
                                        stack = stack + entry
                                        scope.launch { loadChildren(entry) }
                                    }
                                    .padding(vertical = 12.dp, horizontal = 8.dp),
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                Text(
                                    if (entry.isDirectory) "▰" else "▤",
                                    color = if (entry.isDirectory) LocalGold else LocalGreen,
                                    fontSize = 22.sp
                                )
                                Column(
                                    modifier = Modifier
                                        .weight(1f)
                                        .padding(start = 13.dp),
                                    verticalArrangement = Arrangement.spacedBy(3.dp)
                                ) {
                                    Text(
                                        entry.displayName,
                                        color = Color.White,
                                        fontSize = 14.sp,
                                        fontWeight = FontWeight.Medium
                                    )
                                    Text(
                                        entryMetadata(entry),
                                        color = LocalMuted,
                                        fontSize = 10.sp
                                    )
                                }
                                if (entry.isDirectory) {
                                    Text("›", color = LocalGreen, fontSize = 22.sp)
                                }
                            }
                            Surface(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(start = 42.dp),
                                color = LocalBorder
                            ) {
                                Spacer(modifier = Modifier.padding(top = 0.5.dp))
                            }
                        }
                    }
                }
            } else if (loading) {
                Text("Đang kiểm tra nguồn LOCAL…", color = LocalMuted)
            } else {
                Card(
                    colors = CardDefaults.cardColors(containerColor = LocalSurface),
                    shape = RoundedCornerShape(16.dp)
                ) {
                    Column(
                        modifier = Modifier.padding(18.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Text(
                            if (failure == null) "Chưa có vị trí để duyệt"
                            else failureMessage(failure!!),
                            color = Color.White,
                            fontWeight = FontWeight.SemiBold
                        )
                        Text(
                            "Chọn vị trí lưu trữ để bắt đầu. Quyền truy cập sẽ được lưu nếu provider hỗ trợ.",
                            color = LocalMuted,
                            fontSize = 12.sp
                        )
                    }
                }
            }
        }
    }
}

private fun failureMessage(reason: LocalStorageFailure): String =
    when (reason) {
        LocalStorageFailure.ACCESS_DENIED -> "Nguồn từ chối quyền truy cập."
        LocalStorageFailure.PERMISSION_REVOKED -> "Quyền truy cập đã mất hoặc bị thu hồi."
        LocalStorageFailure.NOT_FOUND -> "Thư mục hoặc tài nguyên không còn tồn tại."
        LocalStorageFailure.UNSUPPORTED -> "Provider không hỗ trợ yêu cầu này."
        LocalStorageFailure.PROVIDER_UNAVAILABLE -> "Provider hiện không khả dụng."
        LocalStorageFailure.INVALID_REFERENCE -> "Địa chỉ tài nguyên không hợp lệ."
        LocalStorageFailure.IO_ERROR -> "Lỗi đọc dữ liệu từ nguồn lưu trữ."
    }

private fun entryMetadata(entry: LocalStorageEntry): String {
    if (entry.isDirectory) return "Thư mục"
    val size = entry.sizeBytes?.let {
        when {
            it < 1024 -> "$it B"
            it < 1024 * 1024 -> "${it / 1024} KB"
            else -> String.format("%.1f MB", it / (1024.0 * 1024.0))
        }
    }
    return listOfNotNull(entry.mimeType, size).joinToString(" · ")
        .ifBlank { "Tệp" }
}
'''.lstrip()

main_path = root / "android/app/src/main/java/com/boszm/app/MainActivity.kt"
main = main_path.read_text(encoding="utf-8")
old = '''        composable("local_files") {
            DestinationPlaceholder("Tệp LOCAL") {
                navController.popBackStack()
            }
        }'''
new = '''        composable("local_files") {
            LocalFilesRoute {
                navController.popBackStack()
            }
        }'''
if old not in main:
    raise SystemExit("MainActivity local_files route anchor not found")
main = main.replace(old, new, 1)
files["android/app/src/main/java/com/boszm/app/MainActivity.kt"] = main

gradle_path = root / "android/app/build.gradle.kts"
gradle = gradle_path.read_text(encoding="utf-8")
if 'implementation(project(":core:domain"))' not in gradle:
    anchor = 'implementation(project(":core:application"))'
    if anchor not in gradle:
        raise SystemExit("app Gradle dependency anchor not found")
    gradle = gradle.replace(
        anchor,
        anchor + '\n    implementation(project(":core:domain"))',
        1
    )
if 'kotlinx-coroutines-android' not in gradle:
    anchor = 'implementation("androidx.navigation:navigation-compose:2.10.2")'
    if anchor not in gradle:
        raise SystemExit("Compose Navigation dependency anchor not found")
    gradle = gradle.replace(
        anchor,
        anchor + '\n    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.11.0")',
        1
    )
files["android/app/build.gradle.kts"] = gradle

for relative, content in files.items():
    atomic_write(root / relative, content)

print("SOURCE_WRITE=PASS")
for relative in files:
    print("CREATED_OR_UPDATED=" + relative)
PY

if bash "$RUNNER" --project "$PROJECT_DIR" > "$TMP_ROOT/build.output" 2>&1; then
    BUILD_EXIT=0
else
    BUILD_EXIT=$?
fi

cat "$TMP_ROOT/build.output"

python3 - "$PROGRESS" "$HISTORY" "$TMP_ROOT/build.output" "$BUILD_EXIT" "$SESSION" <<'PY'
import os
import sys
import tempfile
from pathlib import Path
from datetime import datetime

progress_path = Path(sys.argv[1])
history_path = Path(sys.argv[2])
build_output_path = Path(sys.argv[3])
build_exit = int(sys.argv[4])
session = sys.argv[5]

def atomic_write(path, content):
    fd, name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".new",
        dir=str(path.parent)
    )
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
        f.write(content)
        f.flush()
        os.fsync(f.fileno())
    os.replace(name, path)

output = build_output_path.read_text(encoding="utf-8", errors="replace")
build_pass = build_exit == 0 and "BUILD_RESULT=PASS" in output
build_status = "PASS" if build_pass else "FAIL"

timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
progress = progress_path.read_text(encoding="utf-8")

progress += f"""

## Tệp LOCAL — first vertical slice — {session}

- Design approval: APPROVED theo xác nhận trực tiếp của Bosz.
- Implementation status: IMPLEMENTED source; build status: {build_status}.
- Provider đầu tiên: Android Storage Access Framework (SAF), `ACTION_OPEN_DOCUMENT_TREE`.
- Phạm vi quyền: chỉ cây thư mục người dùng chủ động chọn; lưu quyền lâu dài khi provider cấp persistable grant.
- Domain: `:core:domain` định nghĩa LocalStorageEntry, capability model, failure model và LocalStoragePort.
- Application: `:core:application` điều phối GetLocalStorageRoot, ConnectLocalStorage và ListLocalStorageChildren.
- Adapter: Android SAF adapter ở app infrastructure; ContentResolver/Uri/Context không đi vào Domain.
- Presentation: page Tệp LOCAL thay route placeholder; chọn vị trí, hiển thị trạng thái nguồn, duyệt thư mục con, metadata và lỗi.
- Capability: ánh xạ từ flags do DocumentsProvider trả về; không suy rộng capability.
- Giới hạn Android: SAF tree picker không cấp quyền toàn bộ thiết bị; Android 11+ giới hạn root internal volume, root volume đáng tin cậy và Download; Android/data và Android/obb bị chặn.
- Không yêu cầu MANAGE_EXTERNAL_STORAGE.
- Chưa triển khai: create, write, rename, delete, copy, move, mở nội dung tệp, MediaStore và TERMUX.
- Build project: `android/`; task mặc định `:app:assembleDebug`.
- Build result: {build_status}; runner exit: {build_exit}.
- Install: NOT REQUESTED.
- Runtime UI: NOT VERIFIED; cần cài APK và chọn thư mục trên thiết bị.
- Source files: LocalStoragePort.kt, LocalStorageUseCases.kt, AndroidSafLocalStorageAdapter.kt, LocalFilesRoute.kt, MainActivity.kt, app/build.gradle.kts.
- Command history: `artifacts/command-history/{session}.md`.
- Updated: {timestamp}.
"""
atomic_write(progress_path, progress)

history = history_path.read_text(encoding="utf-8")
history = history.replace(
    "- Execution status: RUNNING.",
    f"- Execution status: {build_status}; build exit: {build_exit}; install: NOT_REQUESTED.",
    1
)
history += f"""

## Execution result

- Completed: {timestamp}.
- Source mutation: PASS.
- Build result: {build_status}.
- Build runner exit: {build_exit}.
- APK install: NOT REQUESTED.
- Runtime UI: NOT VERIFIED.
- Progress updated atomically.
"""
atomic_write(history_path, history)
PY

# ==================== REPORT ====================
printf '\n========== REPORT ==========\n'
printf 'SESSION=%s\n' "$SESSION"
printf 'CLOUD_BASELINE=%s\n' "$CLOUD_BASELINE"
printf 'LOCAL_BASELINE=%s\n' "$LOCAL_BASELINE"
printf 'BUILD_EXIT=%s\n' "$BUILD_EXIT"
printf 'INSTALL=NOT_REQUESTED\n'
printf 'RUNTIME_UI=NOT_VERIFIED\n'
printf 'BACKUP_ROOT=%s\n' "$BACKUP_ROOT"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"

printf '\n--- TOUCHED FILES ---\n'
git -C "$GIT_ROOT" status -s

printf '\n--- SHA256 ---\n'
sha256sum \
    "$SOURCE_ROOT/android/core/domain/src/main/kotlin/com/boszm/core/domain/storage/LocalStoragePort.kt" \
    "$SOURCE_ROOT/android/core/application/src/main/kotlin/com/boszm/core/application/storage/LocalStorageUseCases.kt" \
    "$SOURCE_ROOT/android/app/src/main/java/com/boszm/app/storage/AndroidSafLocalStorageAdapter.kt" \
    "$SOURCE_ROOT/android/app/src/main/java/com/boszm/app/LocalFilesRoute.kt" \
    "$SOURCE_ROOT/android/app/src/main/java/com/boszm/app/MainActivity.kt" \
    "$SOURCE_ROOT/android/app/build.gradle.kts" \
    "$PROGRESS" "$HISTORY"

printf '\n--- GIT DIFF HEAD -- STAT ---\n'
git -C "$GIT_ROOT" diff HEAD --stat
__ww_rc=$?
# Cleanup trace/trap
set +x 2>/dev/null || true
exec 10>&- 2>/dev/null || true
trap - DEBUG 2>/dev/null || true
exit "$__ww_rc"

```


## Execution result

- Completed: 2026-12-29T07:34:40+07:00.
- Source mutation: PASS.
- Build result: PASS.
- Build runner exit: 0.
- APK install: NOT REQUESTED.
- Runtime UI: NOT VERIFIED.
- Progress updated atomically.
