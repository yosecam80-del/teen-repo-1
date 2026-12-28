# BoszM Progress

## 1. Trạng thái hiện tại

- Trạng thái khởi tạo: LOCAL BOOTSTRAP
- Source root: `BoszM/`
- Cloud repository: `yosecam80-del/teen-repo-1`
- Cloud branch: `main`
- Cloud baseline: repository đang rỗng theo lần khảo sát GitHub API gần nhất; chưa có source hoặc `BoszM/Progress.md`.
- Đồng bộ Cloud: NOT SYNCED
- Source implementation: CHƯA KHỞI TẠO

## 2. Baseline kiến trúc

Sổ neo đặc tả: `Sổ neo đặc tả BoszM.md` (Version 1.0, trạng thái Proposed).

Phạm vi nền tảng:
- Android Native.
- Modular Monolith + Clean Architecture + Ports and Adapters.
- Domain Core độc lập UI, AI, Cloud và implementation của provider.
- Hai Storage Domain độc lập: `LOCAL` và `TERMUX`.
- Bảo toàn capability, quyền truy cập, ngữ nghĩa provider và tính toàn vẹn dữ liệu.

Tài liệu kiến trúc là baseline đặc tả, không chứng minh source code đã được triển khai.

## 3. Trạng thái công việc

### Hoàn tất
- Khởi tạo cấu trúc hồ sơ Local.
- Khởi tạo khu vực lưu lịch sử khối lệnh.
- Ghi nhận baseline Cloud hiện tại là repository rỗng.

### Đang thực hiện
- Chưa có source implementation.
- Chưa có cấu hình build riêng cho BoszM.

### Tiếp theo
1. Khảo sát và chốt cấu hình công nghệ/build dựa trên môi trường Termux thực tế.
2. Đối chiếu script của `android-build`, chỉ tái sử dụng qua interface hiện có, không sửa toolkit khi chưa có phạm vi riêng.
3. Thiết kế cấu trúc source BoszM phù hợp sổ neo đặc tả.
4. Tạo source sau khi phạm vi được chốt.

## 4. Hồ sơ lệnh

Lịch sử khối lệnh được lưu riêng tại:
`artifacts/command-history/`

Mỗi lệnh có một bản ghi độc lập. Trạng thái chỉ được cập nhật theo output thực thi thực tế.

## 5. Quy tắc đồng bộ

- Local là nơi thực thi và lưu thay đổi.
- GitHub là baseline Cloud chỉ đọc trong quy trình khảo sát của AI.
- Không xem file Local là đã đồng bộ Cloud nếu chưa xác nhận bằng GitHub API.
- Không ghi SHA hoặc nội dung lịch sử lệnh vào sổ tiến độ.
