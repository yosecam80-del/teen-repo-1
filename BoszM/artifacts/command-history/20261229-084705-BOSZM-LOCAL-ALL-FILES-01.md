# CTRL-1 | 20261229-084705-BOSZM-LOCAL-ALL-FILES-01

- Objective: triển khai All files access cho Tệp LOCAL, giữ SAF fallback.
- Approval: Bosz đã duyệt; ứng dụng dùng cá nhân, không phát hành.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: 259345adb33d540563bcd03c6bc9a7b86bb5281e.
- Local baseline: 259345adb33d540563bcd03c6bc9a7b86bb5281e.
- Project: android/.
- Permission: MANAGE_EXTERNAL_STORAGE.
- Provider: Android filesystem + SAF fallback.
- Backup: NOT_REQUIRED.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-084705-BOSZM-LOCAL-ALL-FILES-01.
- Execution status: GENERATED.

## Exact command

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

GIT_ROOT="$(git -C "$HOME/teen-repo-1" rev-parse --show-toplevel)"
GIT_ROOT="$(realpath -e "$GIT_ROOT")"
SOURCE_ROOT="$(realpath -e "$GIT_ROOT/BoszM")"
PROJECT_DIR="$(realpath -e "$SOURCE_ROOT/android")"
RUNNER="$(realpath -e "$SOURCE_ROOT/tools/BoszMbuild")"

CLOUD_BASELINE="259345adb33d540563bcd03c6bc9a7b86bb5281e"
LOCAL_BASELINE="$(git -C "$GIT_ROOT" rev-parse HEAD)"

SESSION="$(date +%Y%m%d-%H%M%S)-BOSZM-LOCAL-ALL-FILES-01"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION"
BACKUP_ROOT="$HOME/None/backup/BoszM/$SESSION"

PROGRESS="$SOURCE_ROOT/Progress.md"
HISTORY="$SOURCE_ROOT/artifacts/command-history/$SESSION.md"

MANIFEST="$PROJECT_DIR/app/src/main/AndroidManifest.xml"
ROUTE="$PROJECT_DIR/app/src/main/java/com/boszm/app/LocalFilesRoute.kt"
ADAPTER="$PROJECT_DIR/app/src/main/java/com/boszm/app/storage/AndroidLocalStorageAdapter.kt"

mkdir -p "$TMP_ROOT" "$(dirname "$HISTORY")"

BACKUP_STATUS="NOT_REQUIRED"

for REL in \
    "BoszM/android/app/src/main/AndroidManifest.xml" \
    "BoszM/android/app/src/main/java/com/boszm/app/LocalFilesRoute.kt" \
    "BoszM/Progress.md"
do
    if ! git -C "$GIT_ROOT" diff --quiet HEAD -- "$REL"; then
        mkdir -p "$BACKUP_ROOT/$(dirname "$REL")"
        cp -p "$GIT_ROOT/$REL" "$BACKUP_ROOT/$REL"
        BACKUP_STATUS="$BACKUP_ROOT"
    fi
done

printf 'SESSION=%s\n' "$SESSION"
printf 'GIT_ROOT=%s\n' "$GIT_ROOT"
printf 'SOURCE_ROOT=%s\n' "$SOURCE_ROOT"
printf 'PROJECT_DIR=%s\n' "$PROJECT_DIR"
printf 'CLOUD_BASELINE=%s\n' "$CLOUD_BASELINE"
printf 'LOCAL_BASELINE=%s\n' "$LOCAL_BASELINE"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"
printf 'BACKUP=%s\n' "$BACKUP_STATUS"

{
    printf '# CTRL-1 | %s\n\n' "$SESSION"
    printf '%s\n' \
        "- Objective: triển khai All files access cho Tệp LOCAL, giữ SAF fallback." \
        "- Approval: Bosz đã duyệt; ứng dụng dùng cá nhân, không phát hành." \
        "- Repository: yosecam80-del/teen-repo-1." \
        "- Branch: main." \
        "- Cloud baseline: $CLOUD_BASELINE." \
        "- Local baseline: $LOCAL_BASELINE." \
        "- Project: android/." \
        "- Permission: MANAGE_EXTERNAL_STORAGE." \
        "- Provider: Android filesystem + SAF fallback." \
        "- Backup: $BACKUP_STATUS." \
        "- Temporary output: $TMP_ROOT." \
        "- Execution status: GENERATED."
    printf '\n## Exact command\n\n```bash\n'
    if [ -f "$0" ]; then
        cat "$0"
    else
        printf '%s\n' "Command source unavailable at execution path."
    fi
    printf '\n```\n'
} > "$HISTORY"

# ==================== MUTATE ====================

python3 - "$MANIFEST" "$ROUTE" "$ADAPTER" <<'PY'
import os
import sys
import tempfile
from pathlib import Path

manifest_path = Path(sys.argv[1])
route_path = Path(sys.argv[2])
adapter_path = Path(sys.argv[3])

def atomic_write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".new",
        dir=str(path.parent)
    )
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
        stream.write(content)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp_name, path)

manifest = manifest_path.read_text(encoding="utf-8")
manifest = manifest.replace(
    '<manifest xmlns:android="http://schemas.android.com/apk/res/android">',
    '<manifest xmlns:android="http://schemas.android.com/apk/res/android">\n'
    '    <uses-permission android:name="android.permission.MANAGE_EXTERNAL_STORAGE" />'
)
atomic_write(manifest_path, manifest)

route = route_path.read_text(encoding="utf-8")

route = route.replace(
    "import android.app.Activity\n",
    "import android.app.Activity\n"
    "import android.content.ActivityNotFoundException\n"
)
route = route.replace(
    "import android.content.Intent\n",
    "import android.content.Intent\n"
    "import android.net.Uri\n"
    "import android.os.Build\n"
    "import android.os.Environment\n"
    "import android.provider.Settings\n"
)
route = route.replace(
    "import com.boszm.app.storage.AndroidSafLocalStorageAdapter",
    "import com.boszm.app.storage.AndroidLocalStorageAdapter"
)
route = route.replace(
    "val context = LocalContext.current.applicationContext\n"
    "    val adapter = remember(context) { AndroidSafLocalStorageAdapter(context) }",
    "val context = LocalContext.current\n"
    "    val adapter = remember(context) { AndroidLocalStorageAdapter(context) }"
)
route = route.replace(
    "var failure by remember { mutableStateOf<LocalStorageFailure?>(null) }",
    "var failure by remember { mutableStateOf<LocalStorageFailure?>(null) }\n"
    "    var fullAccessGranted by remember { mutableStateOf(adapter.hasAllFilesAccess()) }"
)
route = route.replace(
    "suspend fun loadRoot() {\n"
    "        loading = true",
    "suspend fun loadRoot() {\n"
    "        fullAccessGranted = adapter.hasAllFilesAccess()\n"
    "        loading = true"
)

route = route.replace(
    "    fun chooseLocation() {",
    """    val fullAccessSettings = rememberLauncherForActivityResult(
        ActivityResultContracts.StartActivityForResult()
    ) {
        scope.launch {
            fullAccessGranted = adapter.hasAllFilesAccess()
            loadRoot()
        }
    }

    fun requestFullAccess() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            val intent = Intent(
                Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION
            ).apply {
                data = Uri.parse("package:${context.packageName}")
            }

            try {
                fullAccessSettings.launch(intent)
            } catch (_: ActivityNotFoundException) {
                fullAccessSettings.launch(
                    Intent(Settings.ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION)
                )
            }
        }
    }

    fun chooseLocation() {"""
)

route = route.replace(
    'LaunchedEffect(Unit) {\n        loadRoot()\n    }',
    'LaunchedEffect(Unit) {\n        fullAccessGranted = adapter.hasAllFilesAccess()\n'
    '        loadRoot()\n    }'
)

route = route.replace(
    """                    Surface(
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
                    }""",
    """                    Text(
                        when {
                            Build.VERSION.SDK_INT < Build.VERSION_CODES.R ->
                                "Thiết bị sử dụng quyền SAF."
                            fullAccessGranted ->
                                "Đã bật quyền truy cập toàn bộ bộ nhớ dùng chung."
                            else ->
                                "Chưa bật quyền truy cập toàn bộ bộ nhớ dùng chung."
                        },
                        color = if (fullAccessGranted) LocalGreen else LocalMuted,
                        fontSize = 12.sp
                    )

                    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
                        Surface(
                            color = Color(0xFF183025),
                            shape = RoundedCornerShape(12.dp),
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable { requestFullAccess() }
                        ) {
                            Text(
                                if (fullAccessGranted)
                                    "⚙  QUẢN LÝ QUYỀN TOÀN BỘ TỆP"
                                else
                                    "🔓  CẤP QUYỀN TOÀN BỘ TỆP",
                                color = LocalGreen,
                                fontWeight = FontWeight.SemiBold,
                                modifier = Modifier.padding(15.dp)
                            )
                        }
                    }

                    Surface(
                        color = Color(0xFF183025),
                        shape = RoundedCornerShape(12.dp),
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable { chooseLocation() }
                    ) {
                        Text(
                            if (stack.isEmpty())
                                "＋  CHỌN THƯ MỤC RIÊNG (SAF)"
                            else
                                "↻  ĐỔI THƯ MỤC RIÊNG (SAF)",
                            color = LocalGreen,
                            fontWeight = FontWeight.SemiBold,
                            modifier = Modifier.padding(15.dp)
                        )
                    }"""
)

atomic_write(route_path, route)

adapter_source = r'''package com.boszm.app.storage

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
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.io.File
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
'''

atomic_write(adapter_path, adapter_source)
PY

set +e
bash "$RUNNER" --project "$PROJECT_DIR" \
    > "$TMP_ROOT/build.output" 2>&1
BUILD_EXIT=$?
set -e

cat "$TMP_ROOT/build.output"

BUILD_RESULT="$(sed -n 's/^BUILD_RESULT=//p' "$TMP_ROOT/build.output" | tail -n 1)"
BUILD_RESULT="${BUILD_RESULT:-UNKNOWN}"

python3 - "$PROGRESS" "$HISTORY" "$SESSION" "$BUILD_RESULT" "$BUILD_EXIT" <<'PY'
import os
import sys
import tempfile
from pathlib import Path
from datetime import datetime

progress_path = Path(sys.argv[1])
history_path = Path(sys.argv[2])
session = sys.argv[3]
build_result = sys.argv[4]
build_exit = sys.argv[5]
timestamp = datetime.now().astimezone().isoformat(timespec="seconds")

def atomic_write(path, content):
    fd, temp_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".new",
        dir=str(path.parent)
    )
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
        stream.write(content)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp_name, path)

progress = progress_path.read_text(encoding="utf-8")
progress += f"""

## Tệp LOCAL — All files access — {session}

- Approval: Bosz đã duyệt triển khai cho mục đích sử dụng cá nhân.
- Permission: khai báo `MANAGE_EXTERNAL_STORAGE`; người dùng tự bật trong Android Special app access.
- Provider ưu tiên: Android filesystem trên shared storage khi All files access được cấp.
- Volume discovery: bộ nhớ trong và volume ngoài/SD/USB được Android mount và cấp quyền.
- SAF: giữ adapter cũ làm fallback khi All files access chưa được cấp hoặc không khả dụng.
- Presentation: có nút mở trang quyền đặc biệt, tự tải lại trạng thái khi quay về ứng dụng.
- Domain: giữ nguyên `LocalStoragePort`, resource locator dạng opaque và capability model.
- Security boundary: canonical path containment; không cho phép tham chiếu thoát khỏi volume đã cấp quyền.
- Android boundary: không truy cập dữ liệu riêng app khác trong Android/data; Android/obb và vùng hệ thống tiếp tục bị hạn chế.
- Build result: {build_result}.
- Build runner exit: {build_exit}.
- Install: NOT REQUESTED.
- Runtime permission and filesystem browsing: NOT VERIFIED.
- Source: AndroidManifest.xml, LocalFilesRoute.kt, AndroidLocalStorageAdapter.kt.
- Command history: `artifacts/command-history/{session}.md`.
- Completed: {timestamp}.
"""
atomic_write(progress_path, progress)

history = history_path.read_text(encoding="utf-8")
history += f"""

## Execution result

- Completed: {timestamp}.
- Build result: {build_result}.
- Build runner exit: {build_exit}.
- Install: NOT REQUESTED.
- Runtime permission: NOT VERIFIED.
- Runtime filesystem browsing: NOT VERIFIED.
"""
atomic_write(history_path, history)
PY

# ==================== REPORT ====================

printf '\n========== REPORT ==========\n'
printf 'SESSION=%s\n' "$SESSION"
printf 'CLOUD_BASELINE=%s\n' "$CLOUD_BASELINE"
printf 'LOCAL_BASELINE=%s\n' "$LOCAL_BASELINE"
printf 'BUILD_RESULT=%s\n' "$BUILD_RESULT"
printf 'BUILD_EXIT=%s\n' "$BUILD_EXIT"
printf 'INSTALL=NOT_REQUESTED\n'
printf 'BACKUP=%s\n' "$BACKUP_STATUS"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"

printf '\n--- TOUCHED FILES ---\n'
git -C "$GIT_ROOT" status -s

printf '\n--- SHA256 ---\n'
sha256sum \
    "$MANIFEST" \
    "$ROUTE" \
    "$ADAPTER" \
    "$PROGRESS" \
    "$HISTORY"

printf '\n--- GIT DIFF HEAD -- STAT ---\n'
git -C "$GIT_ROOT" diff HEAD --stat

printf '\n--- BUILD LOG ---\n'
grep '^BUILD_LOG=' "$TMP_ROOT/build.output" | tail -n 1 || true

__ww_rc=$?
# Cleanup trace/trap
set +x 2>/dev/null || true
exec 10>&- 2>/dev/null || true
trap - DEBUG 2>/dev/null || true
exit "$__ww_rc"

```


## Execution result

- Completed: 2026-12-29T08:47:32+07:00.
- Build result: PASS.
- Build runner exit: 0.
- Install: NOT REQUESTED.
- Runtime permission: NOT VERIFIED.
- Runtime filesystem browsing: NOT VERIFIED.
