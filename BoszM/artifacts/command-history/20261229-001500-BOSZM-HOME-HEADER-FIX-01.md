# Command History: 20261229-001500-BOSZM-HOME-HEADER-FIX-01

- Session: 20261229-001500-BOSZM-HOME-HEADER-FIX-01
- Generated: 2026-12-29T00:06:27+07:00
- Objective: Đưa hamburger menu về góc trái, cạnh thương hiệu BOSZM; cập nhật trạng thái Home và build lại.
- Cloud baseline: yosecam80-del/teen-repo-1, branch main, commit 3c1ab9bc5655f686164febe3b495955742053483.
- Files: HomeScreen.kt, Progress.md.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261229-001500-BOSZM-HOME-HEADER-FIX-01.
- Temp: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-001500-BOSZM-HOME-HEADER-FIX-01.
- Status: GENERATED.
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
GIT_ROOT="$(git -C "$HOME/teen-repo-1" rev-parse --show-toplevel)"
GIT_ROOT="$(realpath "$GIT_ROOT")"
SOURCE_ROOT="$(realpath "$GIT_ROOT/BoszM")"

HOME_SCREEN="$SOURCE_ROOT/android/app/src/main/java/com/boszm/app/HomeScreen.kt"
PROGRESS="$SOURCE_ROOT/Progress.md"
RUNNER="$SOURCE_ROOT/tools/BoszMbuild"

SESSION="20261229-001500-BOSZM-HOME-HEADER-FIX-01"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION"
BACKUP_ROOT="$HOME/None/backup/BoszM/$SESSION"
HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"
HISTORY="$HISTORY_DIR/$SESSION.md"
BASELINE="$(git -C "$GIT_ROOT" rev-parse HEAD)"

mkdir -p "$TMP_ROOT" "$BACKUP_ROOT" "$HISTORY_DIR"

cp -p "$HOME_SCREEN" "$BACKUP_ROOT/HomeScreen.kt"
cp -p "$PROGRESS" "$BACKUP_ROOT/Progress.md"

# ==================== MUTATE ====================
HEADER_FILE="$TMP_ROOT/home-header.txt"
HOME_TMP="$TMP_ROOT/HomeScreen.kt.new"
PROGRESS_TMP="$TMP_ROOT/Progress.md.new"

cat > "$HEADER_FILE" <<'HEADER'
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                Column(horizontalAlignment = Alignment.Start) {
                    Text(
                        text = "☰",
                        color = PortalGreen,
                        fontSize = 27.sp,
                        modifier = Modifier
                            .clickable { menuExpanded = true }
                            .padding(horizontal = 8.dp, vertical = 2.dp)
                    )

                    DropdownMenu(
                        expanded = menuExpanded,
                        onDismissRequest = { menuExpanded = false }
                    ) {
                        DropdownMenuItem(
                            text = { Text("Cài đặt") },
                            onClick = {
                                menuExpanded = false
                                onNavigate("settings")
                            }
                        )
                        DropdownMenuItem(
                            text = { Text("Hoạt động") },
                            onClick = {
                                menuExpanded = false
                                onNavigate("activity")
                            }
                        )
                    }
                }

                Column {
                    Text(
                        text = "BOSZM",
                        color = Color.White,
                        fontSize = 25.sp,
                        fontWeight = FontWeight.Bold,
                        letterSpacing = 3.sp
                    )
                    Text(
                        text = "COSMIC PORTAL",
                        color = MutedText,
                        fontSize = 9.sp,
                        letterSpacing = 2.5.sp
                    )
                }
            }

HEADER

awk -v replacement_file="$HEADER_FILE" '
BEGIN {
    while ((getline line < replacement_file) > 0) {
        if (replacement != "") replacement = replacement "\n"
        replacement = replacement line
    }
    close(replacement_file)
}
!inside && $0 == "            Row(" {
    print replacement
    inside = 1
    next
}
inside && $0 == "            Column(verticalArrangement = Arrangement.spacedBy(5.dp))" {
    inside = 0
    print
    next
}
!inside {
    print
}
' "$HOME_SCREEN" > "$HOME_TMP"

mv -f "$HOME_TMP" "$HOME_SCREEN"

cp -p "$PROGRESS" "$PROGRESS_TMP"

cat >> "$PROGRESS_TMP" <<'PROGRESS_NOTE'

## Home Presentation status correction — 20261229-001500-BOSZM-HOME-HEADER-FIX-01

- Cloud baseline: 3c1ab9bc5655f686164febe3b495955742053483.
- Previous Termux build session: 20261229-000003-boszmbuild.
- Previous build output: BUILD_RESULT=PASS, GRADLE_EXIT=0, APK_COUNT=1.
- Home Presentation source status: IMPLEMENTED; build evidence recorded separately.
- Runtime UI status: NOT VERIFIED; no device installation/opening or screenshot evidence recorded.
- Approved header alignment: hamburger menu at upper-left, BOSZM brand adjacent to it.
- This change moves the menu to the left of the brand; menu destinations remain Cài đặt and Hoạt động.
- Rebuild result for this correction: pending Termux execution output.
PROGRESS_NOTE

mv -f "$PROGRESS_TMP" "$PROGRESS"

# CTRL-1: lưu nguyên văn lệnh thực thi.
{
    cat <<HISTORY_META
# Command History: $SESSION

- Session: $SESSION
- Generated: $(date -Iseconds)
- Objective: Đưa hamburger menu về góc trái, cạnh thương hiệu BOSZM; cập nhật trạng thái Home và build lại.
- Cloud baseline: yosecam80-del/teen-repo-1, branch main, commit $BASELINE.
- Files: HomeScreen.kt, Progress.md.
- Backup: $BACKUP_ROOT.
- Temp: $TMP_ROOT.
- Status: GENERATED.
- Exact executable payload follows.

\`\`\`bash
HISTORY_META
    cat "$0"
    printf '\n%s\n' '```'
} > "$HISTORY"

BUILD_RC=0
bash "$RUNNER" --project "$SOURCE_ROOT/android" :app:assembleDebug || BUILD_RC=$?

# ==================== REPORT ====================
printf '\n========== REPORT ==========\n'
printf 'SESSION=%s\n' "$SESSION"
printf 'BASELINE=%s\n' "$BASELINE"
printf 'BUILD_EXIT=%s\n' "$BUILD_RC"
printf 'HOME_SCREEN=%s\n' "$HOME_SCREEN"
printf 'PROGRESS=%s\n' "$PROGRESS"
printf 'HISTORY=%s\n' "$HISTORY"
printf 'BACKUP_ROOT=%s\n' "$BACKUP_ROOT"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"

APK="$SOURCE_ROOT/android/app/build/outputs/apk/debug/app-debug.apk"
if [ -f "$APK" ]; then
    printf 'APK_PATH=%s\n' "$APK"
    printf 'APK_SHA256='
    sha256sum "$APK"
else
    printf 'APK=NOT_FOUND\n'
fi

printf '\n--- TOUCHED FILES ---\n'
git -C "$GIT_ROOT" status --short

printf '\n--- SHA256 ---\n'
sha256sum "$HOME_SCREEN" "$PROGRESS" "$HISTORY"

printf '\n--- GIT STATUS -s ---\n'
git -C "$GIT_ROOT" status -s

printf '\n--- GIT DIFF HEAD -- STAT ---\n'
git -C "$GIT_ROOT" diff HEAD --stat

if [ "$BUILD_RC" -eq 0 ]; then
    printf '\nBUILD_RESULT=PASS\n'
else
    printf '\nBUILD_RESULT=FAIL\n'
fi

exit "$BUILD_RC"
# Cleanup trace/trap
set +x 2>/dev/null || true
exec 10>&- 2>/dev/null || true
trap - DEBUG 2>/dev/null || true

```
