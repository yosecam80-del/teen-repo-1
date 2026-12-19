# Anchor.md — Sổ Neo Dự Án `ui-auto`

## 1. Mục tiêu, Phạm vi, Ràng buộc, Realpath
- **Mục tiêu:** Vận hành và kiểm chứng bộ công cụ tự động hóa UI `ui-auto` (YADB quan sát/nhập liệu + điều khiển ADB/UI2 + Flow) trên môi trường Termux không root và ứng dụng mục tiêu `dev.bosz.localfm`.
- **Phạm vi hiện tại:** Ổn định bộ test & dò endpoint thiết bị động, xác nhận `bin/ui-auto doctor`, và kiểm chứng thao tác UI thực tế trên `dev.bosz.localfm`.
- **Ràng buộc bắt buộc:**
  - Toàn bộ mã nguồn làm việc nằm trong bộ nhớ nội bộ Termux (`/data/data/com.termux/files/home/teen-repo-1/ui-auto`), không lưu mã nguồn/thực thi trực tiếp trên `/sdcard/`.
  - Hồ sơ sống đặt tại `/data/data/com.termux/files/home/teen-repo-1/ui-auto`; backup phiên đặt tại `~/None/backup/ui-auto/<session>/`; log/tạm đặt tại `~/None/tmp/ui-auto/<session>/` (cấm dùng `/tmp` hoặc `~/tmp`).
  - Endpoint ADB động lấy IPv4 từ `wlan0` (`ifconfig`) ghép cố định cổng `:5555` khi không truyền `--serial`.
- **Realpath xác minh:**
  - Repo: `/data/data/com.termux/files/home/teen-repo-1/ui-auto`
  - Hồ sơ sống: `/data/data/com.termux/files/home/teen-repo-1/ui-auto`
  - Backup phiên này: `/data/data/com.termux/files/home/None/backup/ui-auto/record-pass-continue-20261218-090042-30442`
  - Temp/Log phiên này: `/data/data/com.termux/files/home/None/tmp/ui-auto/record-pass-continue-20261218-090042-30442`

## 2. Quyết định Kỹ thuật và Lý do
- **Endpoint ADB động `<wlan0_ipv4>:5555`:** Tránh ghép nhầm thiết bị khác trong `adb devices` (ví dụ `emulator-5554`) và không dùng `ip addr` (dễ lỗi netlink trên Android 13+ không root); ưu tiên dò IPv4 của `wlan0` qua `ifconfig` + `:5555`.
- **Selector CLI cho `bin/ui-auto tap`:** Subcommand `tap` nhận `Selector` qua các cờ như `--text`, `--exact`, `--regex`, `--resource-id`, `--content-desc`, không nhận cặp tọa độ thô `x y`.
- **Đưa app đích lên foreground trước khi thao tác UI:** Tránh trạng thái `no_match` khi cửa sổ hiện hành đang là `com.termux/.app.TermuxActivity` thay vì `dev.bosz.localfm/.MainActivity`.

## 3. Cấu trúc, Bản đồ File và SHA256 Cốt lõi
- `/data/data/com.termux/files/home/teen-repo-1/ui-auto/bin/ui-auto`: `160162060f1caffd89b7abc9e7ac66bca7085f375af19053b31190063baa6d9a`
- `/data/data/com.termux/files/home/teen-repo-1/ui-auto/engine/contracts.py`: `28d4e17939e9d9e48714577e72e63f62779c6c7c97babf1d9f00538918e4d6ff`
- `/data/data/com.termux/files/home/teen-repo-1/ui-auto/engine/device.py`: `9b8975a7ed4806dd8e4fb7aece0dc5cbfef83fe902643a2b15df5bbe087ffdd2`
- `/data/data/com.termux/files/home/teen-repo-1/ui-auto/tests/test_contracts.py`: `3c70736cb0192d71b1c15108eb6f33828dfb9709a3478c3782416d631287f77d`

## 4. Phụ thuộc Đã Xác minh và Giới hạn Chưa Xác minh
- **Đã xác minh:** Python 3, `pytest`, `adb`, `ifconfig`, `/data/local/tmp/yadb` (`exit_code=0`), `uiautomator2` (`3.7.1`), endpoint khả dụng gần nhất `192.168.1.95:5555`.
- **Giới hạn chưa xác minh:** Chưa kiểm chứng đầy đủ mọi thao tác `long-press`, `swipe`, `keyevent`, `type --clear`, `run`, so sánh đầy đủ `--driver ui2` trên `dev.bosz.localfm`, và chưa commit thay đổi lên `main`.
