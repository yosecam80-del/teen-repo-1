# BoszM Progress

## 1. Trạng thái hiện tại

- Production source: CHƯA KHỞI TẠO.
- Android build runner: `tools/BoszMbuild`.
- Build baseline: AndroidX temporary smoke lab đã PASS.
- Smoke lab là môi trường kiểm chứng cấu hình, không phải production source.
- Sổ neo kiến trúc: `Sổ neo đặc tả BoszM.md`, Version 1.0, Architecture Baseline / Proposed.

## 2. Build configuration đã PASS

Phạm vi xác nhận: temporary AndroidX smoke lab.

| Thành phần | Cấu hình đã PASS |
|---|---|
| Android Gradle Plugin | `9.6.0-rc01` |
| Compose Compiler plugin | `2.5.0` |
| Gradle runtime | `9.9.4` |
| JDK | `21` |
| Android SDK | API `37`, minor API `2` |
| Build Tools | `37.0.0` |
| compileSdk | API `37`, minor API `2` |
| targetSdk | `37` |
| minSdk | `24` trong smoke lab, chưa khóa cho production |
| Java source/target | `17` |
| Kotlin JVM target | `17` |
| Compose BOM | `2026.12.00` |
| Repository | Google, Maven Central |
| Gradle repository policy | `FAIL_ON_PROJECT_REPOS` |
| Default build task | `:app:assembleDebug` |

### AndroidX dependencies đã được smoke build

- Compose: UI, Runtime, Foundation, Material, Material3 qua Compose BOM.
- UI/platform: Activity Compose `1.13.1`, Core KTX `1.20.0`, AppCompat `1.8.0`.
- Architecture: Lifecycle Runtime KTX, Runtime Compose, ViewModel Compose `2.11.1`; SavedState KTX `1.5.0`.
- Navigation: Navigation Compose `2.10.2`; Navigation3 Runtime/UI `1.2.2`.
- Database: Room3 Runtime `3.0.3`; SQLite, SQLite KTX, SQLite Framework `2.7.1`.
- Storage: DataStore Preferences `1.3.0`.
- Background: Work Runtime KTX `2.12.0`.
- Paging: Paging Runtime, Paging Compose `3.5.3`.
- Security: Security Crypto `1.1.0`.
- Media: Media3 ExoPlayer, Media3 UI `1.11.2`.
- System: DocumentFile `1.1.0`, WebKit `1.18.0`, Fragment KTX `1.9.2`, Window `1.5.1`.

### Ranh giới kết quả build

- PASS xác nhận dependency resolution, compilation, APK packaging, zipalign và APK signature verification trong smoke lab.
- Không đồng nghĩa mọi thư viện đã được kiểm chứng hành vi runtime.
- Room3 mới kiểm tra runtime dependency; DAO/compiler integration chưa được xác nhận.
- AGP `9.6.0-rc01` là release candidate, không phải stable.
- Không tự suy rộng cấu hình smoke lab thành cấu hình production.

## 3. Kiến trúc nền tảng

- Android Native.
- Modular Monolith + Clean Architecture + Ports and Adapters.
- Dependency direction: Presentation → Application → Domain.
- Infrastructure triển khai Domain contracts; Domain không phụ thuộc Infrastructure.
- Domain Core độc lập Android, UI, Compose, Termux, AI, Cloud và thư viện bên thứ ba.
- Hai Storage Domain độc lập: `LOCAL` và `TERMUX`.
- Phân biệt Permission, Capability và Operation Authorization.
- Bảo toàn resource locator, provider semantics và data integrity.
- Lỗi phải tường minh; operation phải quan sát được và kiểm thử theo contract.

## 4. Phạm vi hiện hành

### Đã hoàn tất

- Khảo sát và tạo AndroidX temporary smoke lab.
- Kiểm chứng build baseline và dependency declarations.
- Tạo runner `tools/BoszMbuild`.
- Xác nhận runner smoke build PASS.
- Lưu build log và command-history trong repository.

### Chưa triển khai

- Production Android Gradle project.
- Production module structure.
- Domain Core implementation.
- Storage provider adapters.
- Application use cases và Presentation.

### Tiếp theo

1. Thiết kế cấu trúc production project theo sổ neo kiến trúc.
2. Chốt module boundaries, dependency graph và composition root.
3. Chỉ tạo production source sau khi thiết kế được duyệt.
4. Giữ smoke lab và runner làm công cụ tham chiếu build.

## 5. Hồ sơ và đồng bộ

- Command history: `artifacts/command-history/`.
- Build logs: `artifacts/command-history/build_log/`.
- Runner: `tools/BoszMbuild`.
- Local là nơi thực thi; GitHub Cloud là baseline chỉ đọc trong quy trình khảo sát.
- Chỉ xác nhận Cloud sync sau khi GitHub API xác nhận file tương ứng.
- Không ghi SHA vào Progress.
- Phiên dọn Progress trước: `20261228-220416-BOSZM-PROGRESS-CLEAN-01`, FAIL do biến `PROGRESS` không được truyền vào tiến trình con.
- Phiên hiện tại: `20261228-221355-BOSZM-CTRL1-REPAIR-01`, trạng thái LOCAL ONLY cho tới khi đồng bộ phiên này.
- Recovery trước: `20261228-220845-BOSZM-PROGRESS-RECOVERY-01`, FAIL do shell diễn giải backtick thành command substitution.
- Cloud baseline trước lượt sửa đã được xác nhận; các history cũ được giữ nguyên.
