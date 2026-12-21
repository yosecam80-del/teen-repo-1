# ui-auto — Android UI Automation Toolkit (Termux Non-Root)

Nền tảng tự động hóa giao diện Android dùng chung cho nhiều dự án trên Termux không root.

## Nguyên tắc kiến trúc

- **YADB (`v1.1.3`) — Chỉ Quan sát & Nhập text Unicode:**
  - Dump UI Tree (`-layout`), chụp màn hình (`-screenshot`), nhập text Unicode (`-keyboard` chế độ append) và xóa ô nhập (`-keyboardClear`).
  - Cấm fallback ngầm sang `uiautomator dump` hoặc `screencap`.
- **ADB gốc (`adb shell input`) — Điều khiển duy nhất:**
  - Thực thi `tap`, `long-press`, `swipe`, `keyevent` theo tọa độ/dữ liệu do YADB cung cấp.
  - Không có driver điều khiển thay thế và không tự thu thập UI trong control adapter.
- **Hợp đồng kết quả (`ActionResult`):**
  - Trạng thái: `REJECTED`, `FAILED`, `UNKNOWN`, `EXECUTED_UNVERIFIED`, `VERIFIED`.
  - `ok: true` chỉ khi `VERIFIED` có `verified_by` (chỉ tầng Verification mới cấp `VERIFIED`).
  - Từ chối chọn khi mục tiêu mơ hồ (`ambiguous`) và không gán mặc định `clickable=True` cho node OCR/Template.

## Lệnh CLI

```bash
ui-auto [--serial SERIAL] [--driver adb] doctor
ui-auto [--serial SERIAL] scan [--ocr]
ui-auto [--serial SERIAL] find --text "Lưu" [--exact] [--regex "..."] [--resource-id "..."] [--content-desc "..."] [--require-clickable] [--require-enabled] [--ocr] [--scroll 4] [--scroll-dir down|up]
ui-auto [--serial SERIAL] [--driver adb] tap --text "Lưu" [--exact] [--ocr] [--scroll 4] [--scroll-dir down|up]
ui-auto [--serial SERIAL] type "Nội dung tiếng Việt" [--clear]
ui-auto [--serial SERIAL] [--driver adb] long-press X Y [--duration-ms 600]
ui-auto [--serial SERIAL] [--driver adb] swipe X1 Y1 X2 Y2 [--duration-ms 300]
ui-auto [--serial SERIAL] [--driver adb] keyevent BACK
ui-auto [--serial SERIAL] wait --text "Xong" [--absent] [--timeout-sec 5.0] [--poll-sec 0.4]
ui-auto [--serial SERIAL] [--driver adb] run /path/to/flow.json
```

## Ví dụ Flow JSON

```json
{
  "name": "sample-flow",
  "stop_on_fail": true,
  "steps": [
    {
      "action": "tap",
      "selector": { "text": "Tìm kiếm", "require_clickable": true },
      "max_retries": 1,
      "timeout_sec": 5.0,
      "postcondition": { "selector": { "text": "Từ khóa" }, "present": true }
    },
    {
      "action": "type",
      "text": "Tệp tiếng Việt.txt",
      "clear": true
    }
  ]
}
```
