# Progress.md — Sổ Tiến Độ `ui-auto`

## 1. Công việc Hoàn thành (Kèm Bằng chứng), Đang làm và Tiếp theo
- **[ĐẠT] Khớp chữ ký `ActionResult` & `Bounds` và chạy bộ test:** `PYTHONPATH=. pytest -q` đạt `18 passed in 0.29s` (phiên `contracts-fix-20261218-011102-27672`, `exit=0`).
- **[ĐẠT] Kiểm tra `bin/ui-auto doctor` với endpoint động `wlan0:5555`:** Trả `"ok": true`, `"serial": "192.168.1.95:5555"`, `"driver": "adb"`, `yadb_exit_code=0`, `uiautomator2_version="3.7.1"` (phiên `contracts-fix-20261218-011102-27672`, `exit=0`).
- **[ĐẠT] Khảo sát chỉ-đọc màn hình chính `dev.bosz.localfm/.MainActivity`:** `bin/ui-auto scan` trả `"ok": true`, `xml_status="OK"`, `node_count=61` (snapshot `obs-1797532131-4cf687a7`, phiên `localfm-focus-scan-20261218-012849-2710`, `exit=0`).
- **[ĐẠT] Kiểm chứng `bin/ui-auto tap --text "☰"` khi `dev.bosz.localfm/.MainActivity` đang foreground:** Trả `"ok": true`, `"status": "VERIFIED"`, `"verified_by": "yadb_snapshot_diff"`, `"xml_changed": true`, `"duration_ms": 86.11`, mở ngăn kéo `31` node (snapshot sau bấm `obs-1797533285-58140bab`, phiên `localfm-focus-tap-menu-20261218-014800-11619`, `exit=0`).
- **[ĐANG LÀM] Ghi đạt sổ và tiếp tục tiến độ trên `dev.bosz.localfm`:** Đóng ngăn kéo menu qua `tap --text "✓ Trang chủ"` và kiểm chứng `scan` sau thao tác ở phiên `record-pass-continue-20261218-090042-30442`.
- **[TIẾP THEO]** Kiểm chứng các thao tác còn lại (`--driver ui2`, `find`, `wait`, `swipe`, `long-press`, `keyevent`, `type --clear`, `run`) sau khi được duyệt từng bước.

## 2. Trạng thái Nguồn, File Đã Chạm và Đường dẫn Backup
- **Trạng thái nguồn:** Bẩn có chủ đích (chưa commit trên nhánh `main`, HEAD `4ab8c50`; trạng thái hiện tại: `## main; M engine/device.py; M tests/test_contracts.py;`).
- **File đã chạm trong repo:** `engine/device.py`, `tests/test_contracts.py`.
- **Đường dẫn backup phiên này:** `/data/data/com.termux/files/home/None/backup/ui-auto/record-pass-continue-20261218-090042-30442`
- **File sổ hiện hành:** `/data/data/com.termux/files/home/teen-repo-1/ui-auto/Anchor.md`, `/data/data/com.termux/files/home/teen-repo-1/ui-auto/Progress.md`

## 3. Nghi vấn, Việc Dừng/Loại bỏ và Kết quả Kiểm chứng Gần nhất
- **Đã làm rõ:** Lần gọi `tap 117 276` (`exit=2`) do sai cú pháp selector của `bin/ui-auto tap`; lần gọi `tap --text "☰"` (`TAP_RC=1`, `no_match`) do lúc bấm cửa sổ foreground là `com.termux/.app.TermuxActivity` chứ chưa đưa `dev.bosz.localfm/.MainActivity` lên trước; hai lần ghi sổ trước dừng do heredoc không nháy đơn (`exit=1`) và thiếu `export TARGET_PKG` cho Python (`KeyError`).
- **Đã loại bỏ:** Không dùng `ip addr` trực tiếp trên Termux không root (dùng `ifconfig` cho `wlan0` + `:5555`); không dùng `/sdcard/` làm nơi chứa code/script thực thi.
- **Kết quả kiểm chứng gần nhất:** Đang chạy bước đóng ngăn kéo (`tap --text "✓ Trang chủ"`) và `scan` xác nhận trạng thái trang chủ trong phiên `record-pass-continue-20261218-090042-30442`.
