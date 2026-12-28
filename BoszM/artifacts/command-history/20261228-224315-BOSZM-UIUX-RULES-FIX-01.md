# Command History: 20261228-224315-BOSZM-UIUX-RULES-FIX-01

- Session: `20261228-224315-BOSZM-UIUX-RULES-FIX-01`
- Generated/executed: 2026-12-28T22:43:16+07:00
- Objective: Sửa lỗi COMMAND_NAME unbound variable, bảo toàn mục UI/UX và ghi incident CTRL-1.
- Approved scope: Chỉ cập nhật `BoszM/Progress.md` và tạo artifacts command-history.
- Cloud baseline: `yosecam80-del/teen-repo-1`, branch `main`, commit `d7badc886140901d6db2d63f3bf510708c0e3e56`.
- Files touched: `BoszM/Progress.md`, `BoszM/artifacts/command-history/20261228-223548-BOSZM-UIUX-RULES-01-INCIDENT-01.md`, `BoszM/artifacts/command-history/20261228-224315-BOSZM-UIUX-RULES-FIX-01.md`.
- Backup: `/data/data/com.termux/files/home/None/backup/BoszM/20261228-224315-BOSZM-UIUX-RULES-FIX-01/Progress.md`.
- Temp: `/data/data/com.termux/files/home/None/tmp/BoszM/20261228-224315-BOSZM-UIUX-RULES-FIX-01`.
- Status: GENERATED; pending runtime output and Cloud sync.
- Continues: `20261228-223548-BOSZM-UIUX-RULES-01`.
- Exact executable payload follows.

```bash
#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

# ==================== SETUP ====================
GIT_ROOT="$(realpath "$GIT_ROOT")"
SOURCE_ROOT="$(realpath "$SOURCE_ROOT")"
PROGRESS="$SOURCE_ROOT/Progress.md"
HISTORY_DIR="$SOURCE_ROOT/artifacts/command-history"

COMMAND_NAME="${SESSION}.md"
COMMAND_HISTORY="$HISTORY_DIR/$COMMAND_NAME"
INCIDENT_NAME="${FAILED_SESSION}-INCIDENT-01.md"
INCIDENT="$HISTORY_DIR/$INCIDENT_NAME"

PROGRESS_TMP="$TMP_ROOT/Progress.md.new"
INCIDENT_TMP="$TMP_ROOT/incident.md.new"
COMMAND_TMP="$TMP_ROOT/command-history.md.new"

mkdir -p "$HISTORY_DIR" "$TMP_ROOT"

# ==================== MUTATE ====================
# Giữ mục UI/UX nếu lệnh trước đã ghi; chỉ thêm khi chưa tồn tại.
if ! grep -Fq '## 6. Quy trình thiết kế UI/UX theo từng lát cắt' "$PROGRESS"; then
    cat >> "$PROGRESS" <<'PROGRESS_EOF'

## 6. Quy trình thiết kế UI/UX theo từng lát cắt

### Phạm vi và thứ tự thực hiện

- Thiết kế tuần tự từng trang, trang con hoặc nhánh chức năng.
- Mỗi lượt chỉ tập trung vào lát cắt đang được thiết kế; không tự mở rộng sang phần chưa đến lượt.
- Sau khi thiết kế một lát cắt, dừng chờ Bosz duyệt trước khi tạo hoặc gắn source tương ứng.
- Chỉ triển khai source cho thiết kế đã được duyệt; tiếp tục theo từng lát cắt, không triển khai trước các phần chưa được duyệt.

### Vòng đời trạng thái

`NOT DESIGNED` → `DESIGNING` → `WAITING APPROVAL` → `APPROVED` → `IMPLEMENTING` → `IMPLEMENTED`

- `NOT DESIGNED`: chưa tới lượt thiết kế.
- `DESIGNING`: đang xây dựng thiết kế.
- `WAITING APPROVAL`: thiết kế hoàn tất, chờ Bosz duyệt.
- `APPROVED`: Bosz đã duyệt thiết kế của lát cắt đó.
- `IMPLEMENTING`: đang triển khai source theo thiết kế đã duyệt.
- `IMPLEMENTED`: source của lát cắt đã được triển khai; chưa tự động đồng nghĩa runtime PASS.

### Quy tắc đánh giá

- Chỉ đánh giá source và kết quả thuộc trang, trang con hoặc nhánh đã được Bosz duyệt.
- Phần chưa tới lượt thiết kế hoặc chưa được duyệt không bị đánh giá FAIL chỉ vì chưa có thiết kế hoặc source.
- Không suy diễn rằng một trang hoặc nhánh đã tồn tại khi chưa có bằng chứng source.
- Chỉ xác nhận PASS khi có bằng chứng kiểm tra tương ứng; phân biệt rõ trạng thái thiết kế, triển khai và runtime.
- Khi phát hiện lỗi, khoanh vùng đúng lát cắt đã triển khai; không kéo các phần chưa tới lượt vào phạm vi đánh giá.

### Ranh giới tài liệu

- `Progress.md` là nơi ghi nhận trạng thái vận hành, kế hoạch tạm và tiến độ.
- Sổ neo đặc tả BoszM và Bộ 3 File Kiến Thức Termux là tài liệu nền bất biến; không chỉnh sửa chúng để ghi tiến độ.
- Command history tiếp tục được lưu riêng tại `artifacts/command-history/` theo CTRL-1.
PROGRESS_EOF
fi

# Ghi nhận lỗi và bản sửa bằng tham chiếu ngắn trong Progress.
printf '\n- Lệnh `%s` FAIL do biến `COMMAND_NAME` không được truyền vào payload; bản sửa tiếp nối: `%s`.\n' \
    "$FAILED_SESSION" "$SESSION" >> "$PROGRESS_TMP"

# Thay Progress nguyên tử, không ghi đè backup.
mv -f "$PROGRESS_TMP" "$PROGRESS"

# Incident riêng, không sửa lịch sử cũ.
cat > "$INCIDENT_TMP" <<INCIDENT_EOF
# Incident: $FAILED_SESSION

- Session lỗi: \`$FAILED_SESSION\`
- Runtime: exit 1.
- Evidence: \`payload.sh: line 58: COMMAND_NAME: unbound variable\`.
- Root cause: Setup không export \`COMMAND_NAME\`; payload chạy với \`set -u\` nhưng tham chiếu biến chưa khai báo.
- Phân loại: lỗi sinh lệnh của AI.
- Tác động: payload đã chạy tới bước cập nhật Progress trước khi dừng tại bước tạo command-history; trạng thái local cần đối chiếu bằng output.
- Xử lý: bản sửa tự khai báo \`COMMAND_NAME\` từ \`SESSION\`, giữ mục UI/UX nếu đã tồn tại và tạo history tiếp nối.
- Continues: \`$SESSION\`.
- Cloud baseline: \`yosecam80-del/teen-repo-1\`, branch \`main\`, commit \`d7badc886140901d6db2d63f3bf510708c0e3e56\`.
INCIDENT_EOF

mv -f "$INCIDENT_TMP" "$INCIDENT"

# Tạo history mới và lưu nguyên văn payload thực thi.
{
    printf '# Command History: %s\n\n' "$SESSION"
    printf -- '- Session: `%s`\n' "$SESSION"
    printf -- '- Generated/executed: %s\n' "$(date --iso-8601=seconds)"
    printf -- '- Objective: Sửa lỗi COMMAND_NAME unbound variable, bảo toàn mục UI/UX và ghi incident CTRL-1.\n'
    printf -- '- Approved scope: Chỉ cập nhật `BoszM/Progress.md` và tạo artifacts command-history.\n'
    printf -- '- Cloud baseline: `yosecam80-del/teen-repo-1`, branch `main`, commit `d7badc886140901d6db2d63f3bf510708c0e3e56`.\n'
    printf -- '- Files touched: `BoszM/Progress.md`, `BoszM/artifacts/command-history/%s`, `BoszM/artifacts/command-history/%s`.\n' "$INCIDENT_NAME" "$COMMAND_NAME"
    printf -- '- Backup: `%s/Progress.md`.\n' "$BACKUP_ROOT"
    printf -- '- Temp: `%s`.\n' "$TMP_ROOT"
    printf -- '- Status: GENERATED; pending runtime output and Cloud sync.\n'
    printf -- '- Continues: `%s`.\n' "$FAILED_SESSION"
    printf -- '- Exact executable payload follows.\n\n'
    printf '```bash\n'
    cat "$PAYLOAD_FILE"
    printf '\n```\n'
} > "$COMMAND_TMP"

mv -f "$COMMAND_TMP" "$COMMAND_HISTORY"

# ==================== REPORT ====================
printf '\n========== REPORT ==========\n'
printf 'FAILED_SESSION=%s\n' "$FAILED_SESSION"
printf 'REPAIR_SESSION=%s\n' "$SESSION"
printf 'STATUS=REPAIR_WRITTEN\n'
printf 'PROGRESS=%s\n' "$PROGRESS"
printf 'INCIDENT=%s\n' "$INCIDENT"
printf 'COMMAND_HISTORY=%s\n' "$COMMAND_HISTORY"
printf 'BACKUP=%s/Progress.md\n' "$BACKUP_ROOT"

printf '\n--- SHA256 ---\n'
sha256sum "$PROGRESS" "$INCIDENT" "$COMMAND_HISTORY" "$BACKUP_ROOT/Progress.md"

printf '\n--- PROGRESS UIUX SECTION ---\n'
sed -n '/## 6. Quy trình thiết kế UI\/UX/,/^## /p' "$PROGRESS"

printf '\n--- GIT STATUS ---\n'
git -C "$GIT_ROOT" status -s

printf '\n--- GIT DIFF HEAD -- STAT ---\n'
git -C "$GIT_ROOT" diff HEAD --stat

```
