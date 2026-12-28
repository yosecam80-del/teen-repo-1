# Command History: 20261228-235900-BOSZM-HOME-WEIGHT-FIX-02

- Session: 20261228-235900-BOSZM-HOME-WEIGHT-FIX-02
- Generated: 2026-12-29T00:00:03+07:00
- Objective: Sửa lỗi import Compose weight và build lại Home.
- Cloud baseline: yosecam80-del/teen-repo-1, branch main, commit aa4e3cc807521681a3514a34e32d48e6785c235e.
- Continues: 20261228-235423-BOSZM-HOME-PRESENTATION-01.
- Supersedes failed repair attempt: 20261228-235955-BOSZM-HOME-WEIGHT-FIX-01.
- Files: HomeScreen.kt, Progress.md.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261228-235900-BOSZM-HOME-WEIGHT-FIX-02.
- Temp: /data/data/com.termux/files/home/None/tmp/BoszM/20261228-235900-BOSZM-HOME-WEIGHT-FIX-02.
- Status: GENERATED.
- Exact executable payload follows.

```bash
#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

# ==================== SETUP ====================
GIT_ROOT="$(git -C "$HOME/teen-repo-1" rev-parse --show-toplevel)"
SOURCE_ROOT="$(realpath "$GIT_ROOT/BoszM")"
HOME_SCREEN="$SOURCE_ROOT/android/app/src/main/java/com/boszm/app/HomeScreen.kt"
PROGRESS="$SOURCE_ROOT/Progress.md"
RUNNER="$SOURCE_ROOT/tools/BoszMbuild"

SESSION="20261228-235900-BOSZM-HOME-WEIGHT-FIX-02"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION"
BACKUP_ROOT="$HOME/None/backup/BoszM/$SESSION"
HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"
HISTORY="$HISTORY_DIR/$SESSION.md"
BASELINE="$(git -C "$GIT_ROOT" rev-parse HEAD)"

mkdir -p "$TMP_ROOT" "$BACKUP_ROOT" "$HISTORY_DIR"
cp -p "$HOME_SCREEN" "$BACKUP_ROOT/HomeScreen.kt"
cp -p "$PROGRESS" "$BACKUP_ROOT/Progress.md"

# ==================== MUTATE ====================
HOME_TMP="$TMP_ROOT/HomeScreen.kt.new"
awk '$0 != "import androidx.compose.foundation.layout.weight" { print }' \
    "$HOME_SCREEN" > "$HOME_TMP"
mv -f "$HOME_TMP" "$HOME_SCREEN"

PROGRESS_TMP="$TMP_ROOT/Progress.md.new"
cp -p "$PROGRESS" "$PROGRESS_TMP"

cat >> "$PROGRESS_TMP" <<'PROGRESS_NOTE'

## Home Presentation repair — 20261228-235900-BOSZM-HOME-WEIGHT-FIX-02

- Continues: 20261228-235423-BOSZM-HOME-PRESENTATION-01.
- Supersedes failed repair attempt: 20261228-235955-BOSZM-HOME-WEIGHT-FIX-01.
- Repair: remove invalid explicit Compose layout weight import only.
- Keep existing Modifier.weight calls inside their Row/Column scopes.
- Build result: pending Termux execution output.
PROGRESS_NOTE

mv -f "$PROGRESS_TMP" "$PROGRESS"

# CTRL-1: lưu nguyên văn script thực thi hiện tại.
{
    cat <<HISTORY_META
# Command History: $SESSION

- Session: $SESSION
- Generated: $(date -Iseconds)
- Objective: Sửa lỗi import Compose weight và build lại Home.
- Cloud baseline: yosecam80-del/teen-repo-1, branch main, commit $BASELINE.
- Continues: 20261228-235423-BOSZM-HOME-PRESENTATION-01.
- Supersedes failed repair attempt: 20261228-235955-BOSZM-HOME-WEIGHT-FIX-01.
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

# Build bằng runner hiện có.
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

printf '\n--- TOUCHED FILES ---\n'
git -C "$GIT_ROOT" status --short

printf '\n--- SHA256 ---\n'
sha256sum "$HOME_SCREEN" "$PROGRESS" "$HISTORY"

printf '\n--- GIT STATUS -s ---\n'
git -C "$GIT_ROOT" status -s

printf '\n--- GIT DIFF HEAD -- STAT ---\n'
git -C "$GIT_ROOT" diff HEAD --stat

if [ "$BUILD_RC" -eq 0 ]; then
    printf '\nHOME_BUILD=PASS\n'
else
    printf '\nHOME_BUILD=FAIL\n'
fi

exit "$BUILD_RC"

```
