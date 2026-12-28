# Command History: 20261229-REPAIR-HOME-HEADER-02

- Session: 20261229-REPAIR-HOME-HEADER-02
- Generated: 2026-12-29T00:11:40+07:00
- Objective: Khôi phục HomeScreen bị cắt cụt và sửa header đúng vị trí.
- Cloud baseline: yosecam80-del/teen-repo-1, branch main, commit 569b9b44c48d4a071a59dadafba5d884ef1a7967.
- Recovery source commit: 3c1ab9bc5655f686164febe3b495955742053483.
- Continues: 20261229-001500-BOSZM-HOME-HEADER-FIX-01.
- Files: HomeScreen.kt, Progress.md.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261229-REPAIR-HOME-HEADER-02.
- Temp: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-REPAIR-HOME-HEADER-02.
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
GIT_ROOT="$(realpath "$(git -C "$HOME/teen-repo-1" rev-parse --show-toplevel)")"
SOURCE_ROOT="$(realpath "$GIT_ROOT/BoszM")"

REL_HOME="BoszM/android/app/src/main/java/com/boszm/app/HomeScreen.kt"
HOME_SCREEN="$GIT_ROOT/$REL_HOME"
PROGRESS="$SOURCE_ROOT/Progress.md"
RUNNER="$SOURCE_ROOT/tools/BoszMbuild"

SESSION="20261229-REPAIR-HOME-HEADER-02"
RECOVERY_REF="3c1ab9bc5655f686164febe3b495955742053483"
BASELINE="$(git -C "$GIT_ROOT" rev-parse HEAD)"

TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION"
BACKUP_ROOT="$HOME/None/backup/BoszM/$SESSION"
HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"
HISTORY="$HISTORY_DIR/$SESSION.md"

RESTORED="$TMP_ROOT/HomeScreen.restored.kt"
HEADER="$TMP_ROOT/HomeScreen.header.kt"
HOME_TMP="$TMP_ROOT/HomeScreen.kt.new"
PROGRESS_TMP="$TMP_ROOT/Progress.md.new"

mkdir -p "$TMP_ROOT" "$BACKUP_ROOT" "$HISTORY_DIR"

cp -p "$HOME_SCREEN" "$BACKUP_ROOT/HomeScreen.kt"
cp -p "$PROGRESS" "$BACKUP_ROOT/Progress.md"

# ==================== MUTATE ====================
# Khôi phục nguyên bản Home từ commit cha đã khảo sát trên Cloud.
git -C "$GIT_ROOT" show "$RECOVERY_REF:$REL_HOME" > "$RESTORED"

# Header mới: menu trái, thương hiệu bên phải.
cat > "$HEADER" <<'HEADER_EOF'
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

HEADER_EOF

# Thay đúng vùng header, giữ nguyên toàn bộ phần thân từ tiêu đề lưu trữ.
awk -v replacement_file="$HEADER" '
BEGIN {
    while ((getline line < replacement_file) > 0) {
        if (replacement != "") replacement = replacement "\n"
        replacement = replacement line
    }
    close(replacement_file)
}
!inside && !done && $0 == "            Row(" {
    print replacement
    inside = 1
    next
}
inside && $0 == "            Column(verticalArrangement = Arrangement.spacedBy(5.dp)) {" {
    inside = 0
    done = 1
    print
    next
}
!inside {
    print
}
' "$RESTORED" > "$HOME_TMP"

mv -f "$HOME_TMP" "$HOME_SCREEN"

cp -p "$PROGRESS" "$PROGRESS_TMP"

cat >> "$PROGRESS_TMP" <<'PROGRESS_EOF'

## Home header repair — 20261229-REPAIR-HOME-HEADER-02

- Continues: 20261229-001500-BOSZM-HOME-HEADER-FIX-01.
- Failure cause: previous awk boundary omitted the opening brace in the next Column line; replacement range consumed the remainder of HomeScreen.kt.
- Recovery source: HomeScreen.kt from commit 3c1ab9bc5655f686164febe3b495955742053483.
- Repair scope: restore complete HomeScreen source, then replace only the header region.
- Approved header: hamburger menu on the left, BOSZM brand adjacent on the right.
- Existing storage groups, destination cards and placeholder page implementation are retained from the recovery source.
- Previous build result: FAIL, Kotlin syntax error caused by truncated source.
- Current rebuild result: pending Termux execution output.
- Runtime UI status: NOT VERIFIED.
PROGRESS_EOF

mv -f "$PROGRESS_TMP" "$PROGRESS"

# CTRL-1: lưu nguyên văn lệnh.
{
    cat <<HISTORY_META
# Command History: $SESSION

- Session: $SESSION
- Generated: $(date -Iseconds)
- Objective: Khôi phục HomeScreen bị cắt cụt và sửa header đúng vị trí.
- Cloud baseline: yosecam80-del/teen-repo-1, branch main, commit $BASELINE.
- Recovery source commit: $RECOVERY_REF.
- Continues: 20261229-001500-BOSZM-HOME-HEADER-FIX-01.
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
printf 'RECOVERY_REF=%s\n' "$RECOVERY_REF"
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
