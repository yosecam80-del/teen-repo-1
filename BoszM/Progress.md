# BoszM Progress

## 1. Trạng thái hiện tại

- Trạng thái khởi tạo Local: PASS
- Đồng bộ Cloud: PASS tại baseline đã xác nhận bên dưới.
- Source root: `BoszM/`
- Cloud repository: `yosecam80-del/teen-repo-1`
- Cloud branch: `main`
- Cloud baseline commit: `a1c3a5305b2bb6d0b04770f5ed655f45712b3594`
- Cloud tree: có Progress và command-history; chưa có Gradle project.
- Source implementation: CHƯA KHỞI TẠO
- Android build runner: ĐÃ ĐỒNG BỘ CLOUD; prerequisite check đang chờ kết quả.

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
- Tạo Progress.md.
- Xác nhận bootstrap chạy thành công qua output Termux.
- Xác nhận Cloud baseline tại commit hiện hành.
- Khảo sát cây source BoszM và runner `android-build`.
- Tạo runner độc lập `tools/boszm-build.sh` tại Local.

### Đang thực hiện
- Chạy kiểm tra prerequisite bằng `bash BoszM/tools/boszm-build.sh --check`.
- Source implementation và Gradle project chưa được khởi tạo.

### Tiếp theo
1. Chạy `--check`, gửi output để xác nhận toolchain runtime.
2. Khi Gradle project được tạo, chạy build qua runner BoszM.
3. Đối chiếu lỗi build theo log thực tế, không sửa SDK/cache tự động.
4. Thiết kế source theo sổ neo đặc tả sau khi chốt cấu trúc.

## 4. Hồ sơ lệnh

Lịch sử khối lệnh được lưu tại:
`artifacts/command-history/`

- Bootstrap: `20261228-151952-LOCAL-BOOTSTRAP-01.md`.
- Bản ghi đối soát: `20261228-153120-RECONCILE-BOOTSTRAP-01.md`.
- Android build survey fix: `20261228-154005-ANDROID-BUILD-SURVEY-FIX-02-01.md`.
- Local build survey: `20261228-154343-BOSZM-LOCAL-BUILD-SURVEY-01.md`.
- Build runner: được ghi riêng trong command-history của phiên tạo runner này; trạng thái ban đầu GENERATED.

Không ghi nội dung nguyên văn lệnh hoặc SHA vào Progress.

## 5. Quy tắc đồng bộ

- Local là nơi thực thi và lưu thay đổi.
- GitHub là baseline Cloud chỉ đọc trong quy trình khảo sát của AI.
- Chỉ xác nhận đồng bộ khi GitHub API trả về file tương ứng.
- AI không ghi, commit hoặc push GitHub.
- Runner đã được xác nhận Cloud. Cập nhật Progress trong phiên kiểm tra này là LOCAL ONLY cho đến lần đồng bộ tiếp theo.

## AndroidX Stack Smoke Lab

- Session: `20261228-170737-androidx-stack-smoke`
- Temporary source: `.build-lab/androidx-stack-smoke-20261228-170737-androidx-stack-smoke`
- Build runner: `tools/boszm-build.sh --project <lab-path>`
- Gradle version observed: `9.9.4`
- Runner exit observed: `1`
- Command-history: `artifacts/command-history/20261228-170737-ANDROIDX-STACK-SMOKE-01.md`
- Status: GENERATED; await user output review before PASS/FAIL.
- Production source: untouched.

## AndroidX Stack Smoke Retry

- Session: `20261228-171500-androidx-stack-smoke-retry`
- Previous session: `20261228-170737-androidx-stack-smoke` (FAIL: deprecated Kotlin jvmTarget DSL).
- Cloud baseline: `4dacaefad1be40a96dde21844ea20dfc16bd86e8`.
- Repair: AGP 9.5.0, built-in Kotlin, Compose compiler plugin 2.4.10, compilerOptions JVM_17.
- Build runner: `tools/boszm-build.sh --project <lab-path>`.
- Status: RETRY IN PROGRESS; await runtime output.
- Production source: untouched.

## AndroidX Stack Smoke Retry Result

- Session: `20261228-171500-androidx-stack-smoke-retry`
- Runner exit: `1`
- Log: `/data/data/com.termux/files/home/None/tmp/BoszM/20261228-171500-androidx-stack-smoke-retry/runner-output.log`
- Status: FAIL; awaiting diagnosis from runtime log.
- Command-history: `artifacts/command-history/20261228-171500-ANDROIDX-STACK-SMOKE-02.md`
