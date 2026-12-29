# CTRL-1 | 20261229-234452-BOSZM-LOCAL-FILES-UI-RESTORE-01

- Timestamp: 2026-12-29T23:45:18+07:00.
- Objective: restore LocalFilesRoute UI elements accidentally removed by the previous full-file replacement.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: 6bb4e32ca34c568447928a0f5932716bdcf90fcd.
- Continues: 20261229-234142-BOSZM-APP-COMPOSITION-LOCAL-DOCUMENT-01.
- Approved scope: restore existing LocalFilesRoute behavior, Progress, build and CTRL-1 history.
- Files touched:
  - android/app/src/main/java/com/boszm/app/LocalFilesRoute.kt
  - Progress.md
  - artifacts/command-history/20261229-234452-BOSZM-LOCAL-FILES-UI-RESTORE-01.md
- Preserved: App composition and LocalDocumentUseCases injection.
- Build result: FAIL.
- Build exit: 1.
- Build output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-234452-BOSZM-LOCAL-FILES-UI-RESTORE-01/build-runner-output.log.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261229-234452-BOSZM-LOCAL-FILES-UI-RESTORE-01.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-234452-BOSZM-LOCAL-FILES-UI-RESTORE-01.
- Runtime UI behavior: NOT VERIFIED.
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

SESSION_ID="$(date +%Y%m%d-%H%M%S)-BOSZM-LOCAL-FILES-UI-RESTORE-01"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION_ID"
BACKUP_ROOT="$HOME/None/backup/BoszM/$SESSION_ID"

APP_ROOT="$SOURCE_ROOT/android/app/src/main/java/com/boszm/app"
ROUTE_FILE="$APP_ROOT/LocalFilesRoute.kt"
PROGRESS_FILE="$SOURCE_ROOT/Progress.md"
HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"
HISTORY_FILE="$HISTORY_DIR/$SESSION_ID.md"
BUILD_LOG="$TMP_ROOT/build-runner-output.log"

mkdir -p "$TMP_ROOT" "$BACKUP_ROOT" "$HISTORY_DIR"

cp -p "$ROUTE_FILE" "$BACKUP_ROOT/LocalFilesRoute.kt"
cp -p "$PROGRESS_FILE" "$BACKUP_ROOT/Progress.md"

printf 'SESSION_ID=%s\n' "$SESSION_ID"
printf 'GIT_ROOT=%s\n' "$GIT_ROOT"
printf 'SOURCE_ROOT=%s\n' "$SOURCE_ROOT"
printf 'ANDROID_ROOT=%s\n' "$ANDROID_ROOT"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"
printf 'BACKUP_ROOT=%s\n' "$BACKUP_ROOT"

# ============================================================
# MUTATE
# ============================================================

cat > "$TMP_ROOT/restore-route.pl" <<'PERL'
use strict;
use warnings;

my $path = shift @ARGV;
open my $input, '<', $path or die "Cannot read route: $!";
local $/;
my $source = <$input>;
close $input;

$source =~ s{
(fontWeight\ =\ if\ \(index\ ==\ stack\.lastIndex\)\ \{\n
\s+FontWeight\.SemiBold\n
\s+\}\ else\ \{\n
\s+FontWeight\.Normal\n
\s+\}\n)
(\s+\))
}{
$1 .
"                                ,\n" .
"                                modifier = Modifier.clickable {\n" .
"                                    val nextStack = stack.take(index + 1)\n" .
"                                    stack = nextStack\n" .
"                                    scope.launch { loadChildren(nextStack.last()) }\n" .
"                                }\n" .
$2
}x;

my $search_and_heading = <<'KOTLIN';
            if (stack.isNotEmpty()) {
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    colors = CardDefaults.cardColors(containerColor = LocalSurface),
                    shape = RoundedCornerShape(13.dp),
                    border = CardDefaults.outlinedCardBorder().copy(
                        brush = androidx.compose.ui.graphics.SolidColor(LocalBorder)
                    )
                ) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(horizontal = 14.dp, vertical = 13.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text("⌕", color = LocalGreen, fontSize = 21.sp)
                        Text(
                            "Tìm kiếm trong thư mục…",
                            color = LocalMuted,
                            fontSize = 13.sp,
                            modifier = Modifier.padding(start = 10.dp)
                        )
                    }
                }

                Text(
                    "NỘI DUNG",
                    color = LocalGreen,
                    fontSize = 11.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 1.4.sp
                )
            }

KOTLIN

$source =~ s{
(\n\s+when\ \{\n\s+loading\ ->\ Text\("Đang\ tải\ danh\ sách…",\ color\ =\ LocalMuted\))
}{
$search_and_heading . $1
}x;

$source =~ s{
loading\ ->\ Text\("Đang\ tải\ danh\ sách…",\ color\ =\ LocalMuted\)
}{
loading -> Text(
                    if (stack.isNotEmpty()) "Đang đọc nội dung…"
                    else "Đang kiểm tra nguồn LOCAL…",
                    color = LocalMuted
                )
}x;

$source =~ s{
return\ listOfNotNull\(entry\.mimeType,\ size\)\.joinToString\(" · "\)
}{
return listOfNotNull(entry.mimeType, size).joinToString(" · ")
        .ifBlank { "Tệp" }
}x;

print $source;
PERL

perl "$TMP_ROOT/restore-route.pl" "$ROUTE_FILE" > "$TMP_ROOT/LocalFilesRoute.kt"
ROUTE_TMP="$(mktemp "$APP_ROOT/.LocalFilesRoute.kt.XXXXXX")"
cat "$TMP_ROOT/LocalFilesRoute.kt" > "$ROUTE_TMP"
mv -f "$ROUTE_TMP" "$ROUTE_FILE"
ROUTE_TMP=""

printf 'LOCAL_FILES_UI_RESTORED=APPLIED\n'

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

PROGRESS_TMP="$(mktemp "$SOURCE_ROOT/.Progress.md.XXXXXX")"
cat "$PROGRESS_FILE" > "$PROGRESS_TMP"

cat >> "$PROGRESS_TMP" <<PROGRESS_ENTRY

## $SESSION_ID - Restore LocalFilesRoute UI regressions

- Cloud baseline: 6bb4e32ca34c568447928a0f5932716bdcf90fcd.
- Continues: 20261229-234142-BOSZM-APP-COMPOSITION-LOCAL-DOCUMENT-01.
- Cause: previous full-file route replacement unintentionally removed existing breadcrumb navigation, search presentation, content heading and blank-name fallback.
- Restored: breadcrumb click navigation, search presentation, content heading, loading context and blank-name fallback.
- Preserved: LocalDocumentUseCases injection and App composition wiring.
- Reader/Editor, Domain, Application, adapter behavior and dependencies: unchanged.
- Build result: $BUILD_RESULT.
- Build exit: $BUILD_EXIT.
- Build output: $BUILD_LOG.
- Backup: $BACKUP_ROOT.
- Temporary output: $TMP_ROOT.
- CTRL-1 history: artifacts/command-history/$SESSION_ID.md.
- Runtime UI behavior: NOT VERIFIED.
- Updated: $(date -Iseconds).
PROGRESS_ENTRY

mv -f "$PROGRESS_TMP" "$PROGRESS_FILE"
PROGRESS_TMP=""

HISTORY_TMP="$(mktemp "$HISTORY_DIR/.$SESSION_ID.XXXXXX")"

{
    cat <<HISTORY_HEADER
# CTRL-1 | $SESSION_ID

- Timestamp: $(date -Iseconds).
- Objective: restore LocalFilesRoute UI elements accidentally removed by the previous full-file replacement.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: 6bb4e32ca34c568447928a0f5932716bdcf90fcd.
- Continues: 20261229-234142-BOSZM-APP-COMPOSITION-LOCAL-DOCUMENT-01.
- Approved scope: restore existing LocalFilesRoute behavior, Progress, build and CTRL-1 history.
- Files touched:
  - android/app/src/main/java/com/boszm/app/LocalFilesRoute.kt
  - Progress.md
  - artifacts/command-history/$SESSION_ID.md
- Preserved: App composition and LocalDocumentUseCases injection.
- Build result: $BUILD_RESULT.
- Build exit: $BUILD_EXIT.
- Build output: $BUILD_LOG.
- Backup: $BACKUP_ROOT.
- Temporary output: $TMP_ROOT.
- Runtime UI behavior: NOT VERIFIED.
- State: GENERATED until Bosz returns execution output.

## Exact executed payload

\`\`\`bash
HISTORY_HEADER
    printf '%s\n' "$CTRL1_PAYLOAD"
    printf '%s\n' '\`\`\`'
} > "$HISTORY_TMP"

mv -f "$HISTORY_TMP" "$HISTORY_FILE"
HISTORY_TMP=""

printf 'HISTORY_CREATED=%s\n' "$HISTORY_FILE"

# ============================================================
# REPORT
# ============================================================

printf '\n===== REPORT: STATION RESULTS =====\n'
printf 'SETUP=PASS\n'
printf 'MUTATE_LOCAL_FILES_UI=PASS\n'
printf 'MUTATE_PROGRESS=PASS\n'
printf 'MUTATE_HISTORY=PASS\n'
printf 'BUILD_RESULT=%s\n' "$BUILD_RESULT"
printf 'BUILD_EXIT=%s\n' "$BUILD_EXIT"

printf '\n===== REPORT: FILES TOUCHED =====\n'
printf '%s\n' \
    "$ROUTE_FILE" \
    "$PROGRESS_FILE" \
    "$HISTORY_FILE"

printf '\n===== REPORT: BACKUP =====\n'
printf '%s\n' "$BACKUP_ROOT"

printf '\n===== REPORT: BUILD OUTPUT =====\n'
tail -n 55 "$BUILD_LOG" || true

printf '\n===== REPORT: SHA256 =====\n'
sha256sum \
    "$ROUTE_FILE" \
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
\`\`\`
