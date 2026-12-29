# CTRL-1 | 20261229-235856-BOSZM-SOURCE-READ-PROCEDURE-01

- Timestamp: 2026-12-29T23:58:56+07:00.
- Objective: anchor source-file reading procedure and Python prohibition.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: aec71643aafac5e650772cb50f334876c1f1cb69.
- Approved scope: Progress.md and CTRL-1 history only.
- Files touched:
  - Progress.md
  - artifacts/command-history/20261229-235856-BOSZM-SOURCE-READ-PROCEDURE-01.md
- Source code: unchanged.
- Dependencies: unchanged.
- Build: NOT RUN; documentation-only change.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261229-235856-BOSZM-SOURCE-READ-PROCEDURE-01.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-235856-BOSZM-SOURCE-READ-PROCEDURE-01.
- State: GENERATED until Bosz returns execution output.

## Exact command payload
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

# ============================================================
# SETUP
# ============================================================

GIT_ROOT="$(git -C "$HOME/teen-repo-1" rev-parse --show-toplevel)"
SOURCE_ROOT="$(realpath "$GIT_ROOT/BoszM")"
PROGRESS_FILE="$SOURCE_ROOT/Progress.md"
HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"

SESSION_ID="$(date +%Y%m%d-%H%M%S)-BOSZM-SOURCE-READ-PROCEDURE-01"
TMP_ROOT="$HOME/None/tmp/BoszM/$SESSION_ID"
BACKUP_ROOT="$HOME/None/backup/BoszM/$SESSION_ID"
HISTORY_FILE="$HISTORY_DIR/$SESSION_ID.md"

SCRIPT_PATH="${BASH_SOURCE[0]}"

mkdir -p "$TMP_ROOT" "$BACKUP_ROOT" "$HISTORY_DIR"

cp -p "$PROGRESS_FILE" "$BACKUP_ROOT/Progress.md"

if [ -f "$SCRIPT_PATH" ]; then
    cp -p "$SCRIPT_PATH" "$TMP_ROOT/command-payload.sh"
fi

printf 'SESSION_ID=%s\n' "$SESSION_ID"
printf 'GIT_ROOT=%s\n' "$GIT_ROOT"
printf 'SOURCE_ROOT=%s\n' "$SOURCE_ROOT"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"
printf 'BACKUP_ROOT=%s\n' "$BACKUP_ROOT"

# ============================================================
# MUTATE
# ============================================================

PROGRESS_TMP="$(mktemp "$SOURCE_ROOT/.Progress.md.$SESSION_ID.XXXXXX")"
cat "$PROGRESS_FILE" > "$PROGRESS_TMP"

cat >> "$PROGRESS_TMP" <<'PROGRESS_ENTRY'

## SOURCE-READ-PROCEDURE - Quy trình đọc file nguồn và giới hạn công cụ

### 1. Nguyên tắc đọc file nguồn

- Phân biệt file gốc, lớp parser/index và đầu ra hiển thị của công cụ.
- Parser/index không khả dụng không đồng nghĩa file gốc không đọc được.
- Đầu ra bị truncate không đồng nghĩa không thể đọc hết file.
- Không kết luận file không truy cập được trước khi thử phương thức đọc trực tiếp phù hợp.
- Không tuyên bố đã đọc toàn bộ nếu mới đọc một phần.

### 2. Trình tự khảo sát bắt buộc

1. Xác định chính xác nguồn, đường dẫn và phiên bản/commit của file.
2. Kiểm tra file gốc có tồn tại và có thể đọc hay không.
3. Đo dung lượng, số dòng, mã hóa và cấu trúc cơ bản.
4. Đọc trực tiếp theo đoạn có giới hạn; ưu tiên ranh giới heading, section, ID hoặc cấu trúc dữ liệu.
5. Với file dài, chia thành nhiều lượt liên tục, giữ thứ tự và phạm vi đã đọc; không cố đổ toàn bộ nội dung vào một lần trả lời.
6. Kiểm tra điểm đầu/cuối và phần tiếp nối để tránh bỏ sót hoặc đọc trùng.
7. Ghi rõ file, nguồn, phiên bản, phạm vi đã đọc và phần còn thiếu.

### 3. Phân biệt trạng thái lỗi

- SOURCE_MISSING: không tìm thấy file gốc tại nguồn đã xác định.
- SOURCE_UNREADABLE: đã thử đọc trực tiếp nhưng không thể truy cập nội dung.
- INDEX_UNAVAILABLE: parser/index hoặc tìm kiếm tài liệu không cung cấp nội dung.
- OUTPUT_TRUNCATED: công cụ cắt ngắn đầu ra; tiếp tục đọc theo đoạn.
- PARTIALLY_READ: mới đọc một phần, chưa đủ căn cứ kết luận toàn file.
- READ_COMPLETE: đã đọc hết phạm vi cần thiết và xác định được điểm kết thúc.

Không được thay thế các trạng thái trên cho nhau.

### 4. Quy tắc công cụ: cấm Python

- Không sử dụng Python tool hoặc Python runtime cho bất kỳ công việc dự án BoszM nào.
- Phạm vi cấm gồm: khảo sát, đọc file, phân tích nội dung, xử lý dữ liệu, chỉnh sửa file, tạo file và sinh lệnh.
- Cloud source: dùng GitHub API đã kết nối để đọc file, tree, commit, lịch sử và quan hệ source.
- File đính kèm/Local: ưu tiên công cụ đọc file trực tiếp không phải Python; có thể dùng shell utilities phù hợp như wc, sed, awk, grep, head, tail và công cụ đọc tài liệu chuyên dụng khi khả dụng.
- Không dùng parser/index làm đường đọc duy nhất khi nội dung gốc có thể truy cập trực tiếp.
- Không tự cài công cụ để đọc file nếu chưa được duyệt.
- Nếu không có phương thức đọc trực tiếp phù hợp, báo UNKNOWN và nêu rõ giới hạn thực tế; không giả vờ đã đọc.

### 5. Chuẩn bằng chứng khi báo cáo

- Phân biệt rõ dữ liệu cloud, file đính kèm và trạng thái Local.
- Ghi commit SHA hoặc phiên bản nguồn khi có.
- Ghi phạm vi dòng/heading/ID thực tế đã đọc.
- Chỉ kết luận trên phần nội dung đã quan sát.
- Không dùng trí nhớ hội thoại thay thế source hiện hành.
- Không dùng việc đọc thành công một đoạn để khẳng định đã đọc toàn bộ file.

### 6. Phạm vi áp dụng

Áp dụng cho mọi lượt khảo sát, phân tích, debug, thiết kế, đề xuất và sinh lệnh thuộc dự án BoszM.

- Updated: $(date -Iseconds).
PROGRESS_ENTRY

mv -f "$PROGRESS_TMP" "$PROGRESS_FILE"

HISTORY_TMP="$(mktemp "$HISTORY_DIR/.$SESSION_ID.XXXXXX")"

{
    cat <<HISTORY_HEADER
# CTRL-1 | $SESSION_ID

- Timestamp: $(date -Iseconds).
- Objective: anchor source-file reading procedure and Python prohibition.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: aec71643aafac5e650772cb50f334876c1f1cb69.
- Approved scope: Progress.md and CTRL-1 history only.
- Files touched:
  - Progress.md
  - artifacts/command-history/$SESSION_ID.md
- Source code: unchanged.
- Dependencies: unchanged.
- Build: NOT RUN; documentation-only change.
- Backup: $BACKUP_ROOT.
- Temporary output: $TMP_ROOT.
- State: GENERATED until Bosz returns execution output.

## Exact command payload
HISTORY_HEADER

    if [ -f "$TMP_ROOT/command-payload.sh" ]; then
        cat "$TMP_ROOT/command-payload.sh"
    else
        printf '%s\n' 'Command runner did not expose a readable script file; exact payload copy unavailable.'
    fi
} > "$HISTORY_TMP"

mv -f "$HISTORY_TMP" "$HISTORY_FILE"

# ============================================================
# REPORT
# ============================================================

printf '\n===== REPORT: STATION RESULTS =====\n'
printf 'SETUP=PASS\n'
printf 'MUTATE_PROGRESS=PASS\n'
printf 'MUTATE_HISTORY=PASS\n'
printf 'BUILD=NOT_RUN_DOCUMENTATION_ONLY\n'

printf '\n===== REPORT: FILES TOUCHED =====\n'
printf '%s\n' "$PROGRESS_FILE" "$HISTORY_FILE"

printf '\n===== REPORT: BACKUP =====\n'
printf '%s\n' "$BACKUP_ROOT"

printf '\n===== REPORT: SHA256 =====\n'
sha256sum "$PROGRESS_FILE" "$HISTORY_FILE"

printf '\n===== REPORT: GIT STATUS =====\n'
git -C "$GIT_ROOT" status -s

printf '\n===== REPORT: DIFF STAT =====\n'
git -C "$GIT_ROOT" diff HEAD --stat

printf '\n===== FINAL RESULT =====\n'
printf 'SESSION_ID=%s\n' "$SESSION_ID"
printf 'HISTORY=%s\n' "$HISTORY_FILE"
printf 'TMP_ROOT=%s\n' "$TMP_ROOT"
__ww_rc=$?
# Cleanup trace/trap
set +x 2>/dev/null || true
exec 10>&- 2>/dev/null || true
trap - DEBUG 2>/dev/null || true
exit "$__ww_rc"
