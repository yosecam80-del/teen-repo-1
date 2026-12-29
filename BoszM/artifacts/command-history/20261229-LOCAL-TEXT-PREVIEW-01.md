# CTRL-1 | 20261229-LOCAL-TEXT-PREVIEW-01

- Generated: 2026-12-29T13:46:56+07:00
- Repository: yosecam80-del/teen-repo-1
- Branch: main
- Cloud baseline: 506a31544243ead601ab29e09729425ff5df32e6
- Local baseline: 506a31544243ead601ab29e09729425ff5df32e6
- Scope: LOCAL read-only UTF-8 preview, maximum 1 MiB.
- Excluded: write, create, rename, delete, copy, move, MediaStore, TERMUX.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261229-LOCAL-TEXT-PREVIEW-01
- Temp/log: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-LOCAL-TEXT-PREVIEW-01
- Build: /data/data/com.termux/files/home/teen-repo-1/BoszM/tools/BoszMbuild --project /data/data/com.termux/files/home/teen-repo-1/BoszM/android
- Install: NOT REQUESTED
- State: GENERATED

## Exact executable command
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

SESSION="20261229-LOCAL-TEXT-PREVIEW-01"
CLOUD_BASELINE="506a31544243ead601ab29e09729425ff5df32e6"
LOCAL_BASELINE="$(git -C "$GIT_ROOT" rev-parse HEAD)"

PROGRESS="$SOURCE_ROOT/Progress.md"
HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"
HISTORY="$HISTORY_DIR/$SESSION.md"
BACKUP_ROOT="$HOME/None/backup/BoszM/$SESSION"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION"

mkdir -p "$HISTORY_DIR" "$BACKUP_ROOT" "$TMP_ROOT"

TARGETS=(
    "android/core/domain/src/main/kotlin/com/boszm/core/domain/storage/LocalStoragePort.kt"
    "android/core/application/src/main/kotlin/com/boszm/core/application/storage/LocalStorageUseCases.kt"
    "android/app/src/main/java/com/boszm/app/storage/AndroidLocalStorageAdapter.kt"
    "android/app/src/main/java/com/boszm/app/storage/AndroidSafLocalStorageAdapter.kt"
    "android/app/src/main/java/com/boszm/app/LocalFilesRoute.kt"
    "android/app/src/main/java/com/boszm/app/MainActivity.kt"
    "Progress.md"
)

for relative in "${TARGETS[@]}"; do
    source="$SOURCE_ROOT/$relative"
    if [ -f "$source" ]; then
        destination="$BACKUP_ROOT/$relative"
        mkdir -p "$(dirname "$destination")"
        cp -p "$source" "$destination"
    fi
done

{
    printf '# CTRL-1 | %s\n\n' "$SESSION"
    printf '%s\n' \
        "- Generated: $(date -Iseconds)" \
        "- Repository: yosecam80-del/teen-repo-1" \
        "- Branch: main" \
        "- Cloud baseline: $CLOUD_BASELINE" \
        "- Local baseline: $LOCAL_BASELINE" \
        "- Scope: LOCAL read-only UTF-8 preview, maximum 1 MiB." \
        "- Excluded: write, create, rename, delete, copy, move, MediaStore, TERMUX." \
        "- Backup: $BACKUP_ROOT" \
        "- Temp/log: $TMP_ROOT" \
        "- Build: $RUNNER --project $PROJECT_DIR" \
        "- Install: NOT REQUESTED" \
        "- State: GENERATED" \
        "" \
        "## Exact executable command" \
        '```bash'
    cat "$0"
    printf '\n%s\n' '```'
} > "$TMP_ROOT/history.new"
mv -f "$TMP_ROOT/history.new" "$HISTORY"

printf 'SESSION=%s\n' "$SESSION"
printf 'GIT_ROOT=%s\n' "$GIT_ROOT"
printf 'SOURCE_ROOT=%s\n' "$SOURCE_ROOT"
printf 'CLOUD_BASELINE=%s\n' "$CLOUD_BASELINE"
printf 'LOCAL_BASELINE=%s\n' "$LOCAL_BASELINE"
printf 'BACKUP_ROOT=%s\n' "$BACKUP_ROOT"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"

# ==================== MUTATE ====================
python3 - "$SOURCE_ROOT" "$SESSION" <<'PY'
import os
import sys
import tempfile
from pathlib import Path

root = Path(sys.argv[1])
session = sys.argv[2]

def atomic_write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(
        prefix="." + path.name + ".",
        suffix=".new",
        dir=str(path.parent)
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_name, path)
    except BaseException:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise

def read(relative):
    return (root / relative).read_text(encoding="utf-8")

def replace_once(content, old, new, label):
    count = content.count(old)
    if count != 1:
        raise RuntimeError(
            f"{label}: expected exactly one anchor, found {count}"
        )
    return content.replace(old, new, 1)

# Domain contract
domain_path = root / "android/core/domain/src/main/kotlin/com/boszm/core/domain/storage/LocalStoragePort.kt"
domain = domain_path.read_text(encoding="utf-8")

domain = replace_once(
    domain,
    "sealed interface LocalStorageResult<out T> {",
    """data class LocalStorageTextPreview(
    val content: String,
    val truncated: Boolean,
    val bytesRead: Int
)

sealed interface LocalStorageResult<out T> {""",
    "Domain preview model"
)

domain = replace_once(
    domain,
    """    suspend fun listChildren(
        parentReference: String
    ): LocalStorageResult<List<LocalStorageEntry>>
}""",
    """    suspend fun listChildren(
        parentReference: String
    ): LocalStorageResult<List<LocalStorageEntry>>

    suspend fun readTextPreview(
        reference: String,
        maxBytes: Int
    ): LocalStorageResult<LocalStorageTextPreview>
}""",
    "Domain read contract"
)

atomic_write(domain_path, domain)

# Application use case
usecase_path = root / "android/core/application/src/main/kotlin/com/boszm/core/application/storage/LocalStorageUseCases.kt"
usecases = usecase_path.read_text(encoding="utf-8")

usecases += """

class ReadLocalTextPreview(
    private val storage: LocalStoragePort
) {
    suspend operator fun invoke(
        reference: String
    ) = storage.readTextPreview(reference, MAX_PREVIEW_BYTES)

    private companion object {
        const val MAX_PREVIEW_BYTES = 1024 * 1024
    }
}
"""

atomic_write(usecase_path, usecases)

# Shared bounded UTF-8 reader
reader_path = root / "android/app/src/main/java/com/boszm/app/storage/LocalTextPreviewReader.kt"
reader_source = r'''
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
'''
atomic_write(reader_path, reader_source.lstrip())

# Filesystem adapter
local_adapter_path = root / "android/app/src/main/java/com/boszm/app/storage/AndroidLocalStorageAdapter.kt"
local_adapter = local_adapter_path.read_text(encoding="utf-8")

local_adapter = replace_once(
    local_adapter,
    "import com.boszm.core.domain.storage.LocalStorageResult\n",
    """import com.boszm.core.domain.storage.LocalStorageResult
import com.boszm.core.domain.storage.LocalStorageTextPreview
""",
    "Filesystem adapter import"
)

local_adapter = replace_once(
    local_adapter,
    "import java.io.File\n",
    """import java.io.File
import java.io.FileInputStream
""",
    "Filesystem input stream import"
)

local_adapter = replace_once(
    local_adapter,
    "    private fun volumesRootEntry() = LocalStorageEntry(",
    """    override suspend fun readTextPreview(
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

    private fun volumesRootEntry() = LocalStorageEntry(""",
    "Filesystem read implementation"
)

atomic_write(local_adapter_path, local_adapter)

# SAF adapter
saf_path = root / "android/app/src/main/java/com/boszm/app/storage/AndroidSafLocalStorageAdapter.kt"
saf = saf_path.read_text(encoding="utf-8")

saf = replace_once(
    saf,
    "import com.boszm.core.domain.storage.LocalStorageResult\n",
    """import com.boszm.core.domain.storage.LocalStorageResult
import com.boszm.core.domain.storage.LocalStorageTextPreview
""",
    "SAF adapter import"
)

saf = replace_once(
    saf,
    "    private fun hasReadGrant(uri: Uri): Boolean =",
    """    override suspend fun readTextPreview(
        reference: String,
        maxBytes: Int
    ): LocalStorageResult<LocalStorageTextPreview> = onIo {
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

        val documentUri = Uri.parse(reference)
        if (
            documentUri.scheme != "content" ||
            documentUri.authority != treeUri.authority ||
            !DocumentsContract.isTreeUri(documentUri) ||
            DocumentsContract.getTreeDocumentId(documentUri) !=
                DocumentsContract.getTreeDocumentId(treeUri)
        ) {
            return@onIo LocalStorageResult.Failure(
                LocalStorageFailure.INVALID_REFERENCE,
                "Tệp không thuộc cây thư mục LOCAL đang kết nối."
            )
        }

        val documentId = DocumentsContract.getDocumentId(documentUri)
        when (val metadata = queryEntry(treeUri, documentId, null)) {
            is LocalStorageResult.Failure -> return@onIo metadata
            is LocalStorageResult.Success -> {
                if (metadata.value.isDirectory) {
                    return@onIo LocalStorageResult.Failure(
                        LocalStorageFailure.UNSUPPORTED,
                        "Chỉ hỗ trợ xem trước tệp, không hỗ trợ thư mục."
                    )
                }
            }
        }

        val stream = resolver.openInputStream(documentUri)
            ?: return@onIo LocalStorageResult.Failure(
                LocalStorageFailure.PROVIDER_UNAVAILABLE,
                "Provider không mở được nội dung tệp."
            )

        stream.use {
            readUtf8Preview(it, maxBytes)
        }
    }

    private fun hasReadGrant(uri: Uri): Boolean =""",
    "SAF read implementation"
)

atomic_write(saf_path, saf)

# Local files navigation callback
files_route_path = root / "android/app/src/main/java/com/boszm/app/LocalFilesRoute.kt"
files_route = files_route_path.read_text(encoding="utf-8")

files_route = replace_once(
    files_route,
    "fun LocalFilesRoute(onBack: () -> Unit, onHome: () -> Unit) {",
    """fun LocalFilesRoute(
    onBack: () -> Unit,
    onHome: () -> Unit,
    onOpenFile: (LocalStorageEntry) -> Unit
) {""",
    "LocalFilesRoute signature"
)

files_route = replace_once(
    files_route,
    """.clickable(enabled = entry.isDirectory) {
                                        stack = stack + entry
                                        scope.launch { loadChildren(entry) }
                                    }""",
    """.clickable(
                                        enabled = entry.isDirectory ||
                                            entry.capabilities.contains(
                                                com.boszm.core.domain.storage.LocalStorageCapability.READ
                                            )
                                    ) {
                                        if (entry.isDirectory) {
                                            stack = stack + entry
                                            scope.launch { loadChildren(entry) }
                                        } else {
                                            onOpenFile(entry)
                                        }
                                    }""",
    "Local file click handling"
)

atomic_write(files_route_path, files_route)

# Dedicated preview page
preview_route_path = root / "android/app/src/main/java/com/boszm/app/LocalTextPreviewRoute.kt"
preview_route_source = r'''
package com.boszm.app

import androidx.activity.compose.BackHandler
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
import androidx.compose.foundation.text.selection.SelectionContainer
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
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.boszm.app.storage.AndroidLocalStorageAdapter
import com.boszm.core.application.storage.ReadLocalTextPreview
import com.boszm.core.domain.storage.LocalStorageFailure
import com.boszm.core.domain.storage.LocalStorageResult
import com.boszm.core.domain.storage.LocalStorageTextPreview
import kotlinx.coroutines.launch

private val PreviewBackground = Color(0xFF050607)
private val PreviewSurface = Color(0xFF111619)
private val PreviewGreen = Color(0xFF8BE28B)
private val PreviewMuted = Color(0xFF9AA6A0)
private val PreviewGold = Color(0xFFE0C36B)

@Composable
fun LocalTextPreviewRoute(
    reference: String,
    displayName: String,
    onBack: () -> Unit,
    onHome: () -> Unit
) {
    val context = LocalContext.current
    val adapter = remember(context) { AndroidLocalStorageAdapter(context) }
    val readPreview = remember(adapter) { ReadLocalTextPreview(adapter) }
    val scope = rememberCoroutineScope()

    var loading by remember { mutableStateOf(true) }
    var failure by remember { mutableStateOf<LocalStorageFailure?>(null) }
    var preview by remember { mutableStateOf<LocalStorageTextPreview?>(null) }

    fun load() {
        scope.launch {
            loading = true
            failure = null
            preview = null
            when (val result = readPreview(reference)) {
                is LocalStorageResult.Success -> preview = result.value
                is LocalStorageResult.Failure -> failure = result.reason
            }
            loading = false
        }
    }

    BackHandler(onBack = onBack)

    LaunchedEffect(reference) {
        load()
    }

    Surface(
        modifier = Modifier.fillMaxSize(),
        color = PreviewBackground
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(horizontal = 18.dp, vertical = 16.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    "BOSZM",
                    color = Color.White,
                    fontSize = 20.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 2.sp,
                    modifier = Modifier.clickable(onClick = onHome)
                )
                Spacer(modifier = Modifier.weight(1f))
                Text(
                    "XEM TỆP",
                    color = PreviewGreen,
                    fontSize = 12.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 1.3.sp
                )
            }

            Text(
                displayName,
                color = Color.White,
                fontSize = 17.sp,
                fontWeight = FontWeight.SemiBold
            )

            when {
                loading -> Text(
                    "Đang đọc bản xem trước…",
                    color = PreviewMuted
                )

                failure != null -> Card(
                    colors = CardDefaults.cardColors(
                        containerColor = PreviewSurface
                    ),
                    shape = RoundedCornerShape(14.dp)
                ) {
                    Column(
                        modifier = Modifier.padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Text(
                            previewFailureMessage(failure!!),
                            color = PreviewGold
                        )
                        Text(
                            "Nội dung gốc không bị thay đổi.",
                            color = PreviewMuted,
                            fontSize = 12.sp
                        )
                    }
                }

                preview != null -> {
                    if (preview!!.truncated) {
                        Text(
                            "Đã giới hạn bản xem trước ở 1 MiB.",
                            color = PreviewGold,
                            fontSize = 12.sp
                        )
                    }

                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        colors = CardDefaults.cardColors(
                            containerColor = PreviewSurface
                        ),
                        shape = RoundedCornerShape(14.dp)
                    ) {
                        SelectionContainer {
                            Text(
                                preview!!.content.ifEmpty {
                                    "Tệp không có nội dung văn bản."
                                },
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(14.dp),
                                color = Color(0xFFE1E8E3),
                                fontFamily = FontFamily.Monospace,
                                fontSize = 12.sp,
                                lineHeight = 18.sp
                            )
                        }
                    }
                }
            }
        }
    }
}

private fun previewFailureMessage(reason: LocalStorageFailure): String =
    when (reason) {
        LocalStorageFailure.ACCESS_DENIED ->
            "Nguồn lưu trữ từ chối quyền đọc."
        LocalStorageFailure.PERMISSION_REVOKED ->
            "Quyền truy cập đã mất hoặc bị thu hồi."
        LocalStorageFailure.NOT_FOUND ->
            "Tệp không còn tồn tại."
        LocalStorageFailure.UNSUPPORTED ->
            "Không thể xem trước tệp này. Chỉ hỗ trợ văn bản UTF-8."
        LocalStorageFailure.PROVIDER_UNAVAILABLE ->
            "Nguồn lưu trữ hiện không khả dụng."
        LocalStorageFailure.INVALID_REFERENCE ->
            "Địa chỉ tệp không hợp lệ."
        LocalStorageFailure.IO_ERROR ->
            "Đã xảy ra lỗi khi đọc nội dung tệp."
    }
'''
preview_route_source = preview_route_source.replace(
    "import androidx.compose.foundation.layout.Arrangement\n",
    "import androidx.compose.foundation.clickable\nimport androidx.compose.foundation.layout.Arrangement\n"
)
atomic_write(preview_route_path, preview_route_source.lstrip())

# Navigation host integration
main_path = root / "android/app/src/main/java/com/boszm/app/MainActivity.kt"
main = main_path.read_text(encoding="utf-8")

main = replace_once(
    main,
    "import android.os.Bundle\n",
    """import android.os.Bundle
import android.net.Uri
""",
    "MainActivity Uri import"
)

main = replace_once(
    main,
    "import androidx.navigation.NavHostController\n",
    """import androidx.navigation.NavHostController
import androidx.navigation.NavType
import androidx.navigation.navArgument
""",
    "Navigation argument imports"
)

main = replace_once(
    main,
    """            LocalFilesRoute(
                onBack = { navController.popBackStack() },
                onHome = {""",
    """            LocalFilesRoute(
                onBack = { navController.popBackStack() },
                onOpenFile = { entry ->
                    navController.navigate(
                        "local_file_preview?reference=${Uri.encode(entry.reference)}&name=${Uri.encode(entry.displayName)}"
                    )
                },
                onHome = {""",
    "LocalFilesRoute navigation callback"
)

main = replace_once(
    main,
    """        composable("local_media") {""",
    """        composable(
            route = "local_file_preview?reference={reference}&name={name}",
            arguments = listOf(
                navArgument("reference") { type = NavType.StringType },
                navArgument("name") { type = NavType.StringType }
            )
        ) { backStackEntry ->
            LocalTextPreviewRoute(
                reference = backStackEntry.arguments?.getString("reference").orEmpty(),
                displayName = backStackEntry.arguments?.getString("name").orEmpty(),
                onBack = { navController.popBackStack() },
                onHome = {
                    navController.navigate("home") {
                        popUpTo("home") { inclusive = false }
                        launchSingleTop = true
                    }
                }
            )
        }

        composable("local_media") {""",
    "Preview navigation destination"
)

atomic_write(main_path, main)

# Progress record
progress_path = root / "Progress.md"
progress = progress_path.read_text(encoding="utf-8")

progress += f"""

## Tệp LOCAL — UTF-8 read-only preview — {session}

- Scope: xem trước nội dung tệp UTF-8, chỉ đọc, giới hạn tối đa 1 MiB.
- Domain: bổ sung LocalStorageTextPreview và readTextPreview contract.
- Application: bổ sung ReadLocalTextPreview use case.
- Filesystem provider: kiểm tra All files access, canonical containment, file existence và read permission tại thời điểm đọc.
- SAF provider: kiểm tra persisted read grant, provider/tree identity và metadata trước khi mở stream.
- Text handling: từ chối dữ liệu có dấu hiệu nhị phân hoặc UTF-8 không hợp lệ; không ghi ngược nội dung.
- Presentation: tệp đọc được mở trang xem trước riêng; hỗ trợ chọn văn bản.
- Excluded: write, create, rename, delete, copy, move, MediaStore và TERMUX.
- Build result: PENDING Termux execution.
- Install: NOT REQUESTED.
- Runtime UI: NOT VERIFIED.
- Command history: `artifacts/command-history/{session}.md`.
- State: GENERATED.
"""
atomic_write(progress_path, progress)

print("MUTATE_SOURCE=COMPLETED")
print("NEW_FILE=android/app/src/main/java/com/boszm/app/storage/LocalTextPreviewReader.kt")
print("NEW_FILE=android/app/src/main/java/com/boszm/app/LocalTextPreviewRoute.kt")
PY

set +e
bash "$RUNNER" --project "$PROJECT_DIR" > "$TMP_ROOT/build.output" 2>&1
BUILD_EXIT=$?
set -e

BUILD_RESULT="$(sed -n 's/^BUILD_RESULT=//p' "$TMP_ROOT/build.output" | tail -n 1)"
BUILD_RESULT="${BUILD_RESULT:-UNKNOWN}"

cat "$TMP_ROOT/build.output"

python3 - "$PROGRESS" "$HISTORY" "$BUILD_RESULT" "$BUILD_EXIT" "$SESSION" <<'PY'
import os
import sys
import tempfile
from pathlib import Path
from datetime import datetime

progress_path = Path(sys.argv[1])
history_path = Path(sys.argv[2])
build_result = sys.argv[3]
build_exit = sys.argv[4]
session = sys.argv[5]
timestamp = datetime.now().astimezone().isoformat(timespec="seconds")

def atomic_write(path, content):
    fd, temp_name = tempfile.mkstemp(
        prefix="." + path.name + ".",
        suffix=".new",
        dir=str(path.parent)
    )
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
        stream.write(content)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp_name, path)

progress = progress_path.read_text(encoding="utf-8")
progress = progress.replace(
    f"## Tệp LOCAL — UTF-8 read-only preview — {session}",
    f"## Tệp LOCAL — UTF-8 read-only preview — {session}",
    1
)
progress += f"""

## Build result — {session}

- Completed: {timestamp}.
- Build result: {build_result}.
- Build runner exit: {build_exit}.
- Install: NOT REQUESTED.
- Runtime UI: NOT VERIFIED.
- Command history: `artifacts/command-history/{session}.md`.
"""
atomic_write(progress_path, progress)

history = history_path.read_text(encoding="utf-8")
history += f"""

## Execution result

- Completed: {timestamp}.
- Build result: {build_result}.
- Build runner exit: {build_exit}.
- Install: NOT REQUESTED.
- Runtime UI: NOT VERIFIED.
- State: {build_result}.
"""
atomic_write(history_path, history)
PY

# ==================== REPORT ====================
printf '\n========== REPORT ==========\n'
printf 'SESSION=%s\n' "$SESSION"
printf 'CLOUD_BASELINE=%s\n' "$CLOUD_BASELINE"
printf 'LOCAL_BASELINE=%s\n' "$LOCAL_BASELINE"
printf 'MUTATE_RESULT=COMPLETED\n'
printf 'BUILD_RESULT=%s\n' "$BUILD_RESULT"
printf 'BUILD_EXIT=%s\n' "$BUILD_EXIT"
printf 'INSTALL=NOT_REQUESTED\n'
printf 'BACKUP_ROOT=%s\n' "$BACKUP_ROOT"
printf 'HISTORY=%s\n' "$HISTORY"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"

printf '\n--- TOUCHED FILES ---\n'
git -C "$GIT_ROOT" status -s

printf '\n--- SHA256 ---\n'
sha256sum \
    "$SOURCE_ROOT/android/core/domain/src/main/kotlin/com/boszm/core/domain/storage/LocalStoragePort.kt" \
    "$SOURCE_ROOT/android/core/application/src/main/kotlin/com/boszm/core/application/storage/LocalStorageUseCases.kt" \
    "$SOURCE_ROOT/android/app/src/main/java/com/boszm/app/storage/AndroidLocalStorageAdapter.kt" \
    "$SOURCE_ROOT/android/app/src/main/java/com/boszm/app/storage/AndroidSafLocalStorageAdapter.kt" \
    "$SOURCE_ROOT/android/app/src/main/java/com/boszm/app/storage/LocalTextPreviewReader.kt" \
    "$SOURCE_ROOT/android/app/src/main/java/com/boszm/app/LocalFilesRoute.kt" \
    "$SOURCE_ROOT/android/app/src/main/java/com/boszm/app/LocalTextPreviewRoute.kt" \
    "$SOURCE_ROOT/android/app/src/main/java/com/boszm/app/MainActivity.kt" \
    "$PROGRESS" \
    "$HISTORY"

printf '\n--- GIT DIFF HEAD -- STAT ---\n'
git -C "$GIT_ROOT" diff HEAD --stat

printf '\n--- BUILD OUTPUT ---\n'
printf '%s\n' "$TMP_ROOT/build.output"

exit "$BUILD_EXIT"
__ww_rc=$?
# Cleanup trace/trap
set +x 2>/dev/null || true
exec 10>&- 2>/dev/null || true
trap - DEBUG 2>/dev/null || true
exit "$__ww_rc"

```


## Execution result

- Completed: 2026-12-29T13:47:33+07:00.
- Build result: PASS.
- Build runner exit: 0.
- Install: NOT REQUESTED.
- Runtime UI: NOT VERIFIED.
- State: PASS.
