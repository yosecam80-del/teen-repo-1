# BoszM Progress

## 1. Trạng thái hiện tại

- Production Android project: ĐÃ KHỞI TẠO tại `android/`.
- App Foundation: source đã được tạo; module boundaries gồm `:app`, `:core:domain`, `:core:application`, `:core:designsystem`.
- Home Presentation: source đã được tạo theo thiết kế đã duyệt; các page chức năng hiện vẫn là placeholder.
- Android build runner: `tools/BoszMbuild`.
- AndroidX temporary smoke lab: baseline kiểm chứng cấu hình, không phải production source.
- Build production gần nhất: PASS, phiên `20261229-071638-BOSZM-HOME-INSETS-FIX-01`.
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
- Tạo production Android Gradle project tại `android/`.
- Tạo module foundation: `:app`, `:core:domain`, `:core:application`, `:core:designsystem`.
- Tạo Home Presentation và các route/page placeholder theo phạm vi đã duyệt.
- Lưu build log và command-history trong repository.

### Chưa triển khai

- Domain Core nghiệp vụ hoàn chỉnh.
- Storage contracts và provider adapters cho LOCAL/TERMUX.
- Application use cases cho LocalDocumentPort đã triển khai và compile PASS; các use cases còn lại và provider adapters chưa hoàn tất.
- Nội dung nghiệp vụ thực tế của các page chức năng.
- Kiểm chứng giao diện runtime trên thiết bị.

### Tiếp theo

1. Build production đã PASS; APK đã được đóng gói và xác minh chữ ký.
2. Cài APK và kiểm tra UI runtime khi được yêu cầu.
3. Tiếp tục thiết kế và triển khai từng page chức năng theo phạm vi được duyệt.
4. Giữ smoke lab và runner làm công cụ tham chiếu build.

## 5. Hồ sơ và đồng bộ

- Command history: `artifacts/command-history/`.
- Build logs: `artifacts/command-history/build_log/`.
- Runner: `tools/BoszMbuild`.
- Local là nơi thực thi; GitHub Cloud là baseline chỉ đọc trong quy trình khảo sát.
- Chỉ xác nhận Cloud sync sau khi GitHub API xác nhận file tương ứng.
- Không ghi SHA vào Progress.
- Phiên dọn Progress trước: `20261228-220416-BOSZM-PROGRESS-CLEAN-01`, FAIL do biến `PROGRESS` không được truyền vào tiến trình con.
- Phiên `20261228-221355-BOSZM-CTRL1-REPAIR-01`: trạng thái LOCAL ONLY cho tới khi đồng bộ phiên đó.
- Recovery trước: `20261228-220845-BOSZM-PROGRESS-RECOVERY-01`, FAIL do shell diễn giải backtick thành command substitution.
- Lệnh `20261228-223548-BOSZM-UIUX-RULES-01` FAIL do `COMMAND_NAME` không được truyền vào payload.
- Lệnh `20261228-224315-BOSZM-UIUX-RULES-FIX-01` chạy exit 0 nhưng gây mất nội dung Progress do thay file bằng temp chưa chứa bản gốc.
- Phục hồi Progress từ cloud baseline trước sự cố; incident được ghi riêng trong command-history.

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

## 7. Home Page BOSZM — UI/UX đã được duyệt

- Design status: APPROVED.
- Approval scope: Home Page בלבד; không suy rộng sang các page chức năng khác.
- Visual direction: Cosmic Portal, Cosmic Black, nền đen sâu, glass cao cấp, xanh lá làm điểm nhấn, vàng phối hợp có chủ đích.
- Home chỉ là trung tâm điều hướng, không nhồi chức năng nghiệp vụ.
- Header: thương hiệu BOSZM và nút menu ba gạch ngang ở góc trái phía trên.
- Menu phụ: Cài đặt, Hoạt động và các tiện ích phụ được bổ sung theo thiết kế riêng.
- Storage group LOCAL:
  - Bento Tệp LOCAL.
  - Bento Phương tiện LOCAL.
- Storage group TERMUX:
  - Bento Tệp TERMUX.
  - Bento Phương tiện TERMUX.
- Mỗi Bento là một lối vào page riêng; không triển khai nội dung page con trong Home.
- Không đặt nút Cài đặt hoặc Hoạt động trực tiếp trên Home.
- Không đặt thanh điều hướng đáy, tìm kiếm hoặc lịch sử hoạt động trên Home.
- LOCAL và TERMUX tiếp tục là hai Storage Domain độc lập.
- Hai lối vào Phương tiện không được mặc định đồng nhất cơ chế truy cập hoặc capability giữa hai domain.
- Trạng thái quyền, khả dụng và lỗi phải được thể hiện trung thực; không tạo dữ liệu giả.
- UI thuần tiếng Việt; định danh kỹ thuật giữ nguyên trong source/backend.
- Home Presentation source đã được tạo. Thiết kế APPROVED và source IMPLEMENTED không đồng nghĩa runtime UI đã được xác minh.

### Trình tự tiếp theo

1. Kiểm tra UI runtime của Home trên thiết bị sau khi APK được cài đặt và mở thành công.
2. Đối chiếu giao diện thực tế với thiết kế Home đã duyệt.
3. Sau khi chốt Home runtime, thiết kế lát cắt chức năng tiếp theo theo đúng quy trình duyệt từng trang.


## 8. App Foundation — đang triển khai

- Architecture approval: APPROVED.
- Production project: `android/`.
- Module boundaries: `:app`, `:core:domain`, `:core:application`, `:core:designsystem`.
- App là composition root và Presentation entry point.
- Domain và Application là Kotlin/JVM modules; Domain không phụ thuộc Android hoặc UI.
- DesignSystem chứa nền tảng giao diện Cosmic Black.
- Navigation Host đã điều hướng Home và các route riêng cho LOCAL/TERMUX, Cài đặt và Hoạt động.
- LOCAL/TERMUX adapters, storage contracts và Home UI chưa thuộc lát cắt này.
- Build configuration tham chiếu smoke lab; minSdk 24 hiện chỉ là giá trị tạm, chưa khóa production.
- AGP 9.6.0-rc01 là release candidate; cần đánh giá lại trước khi khóa nền tảng ổn định.
- Implementation status: source đã được tạo trong phiên này; runtime build phải được ghi nhận riêng theo output.
- Session: `20261228-233101-BOSZM-APP-FOUNDATION-01`.
- Cloud baseline: `48330e177693e2b4e2dfc2e3ef88fc2f20a5a568`.

## Build log hygiene

- Build runner: Gradle output uses `--quiet` to reduce routine task noise while retaining errors and build result.
- Generated Gradle logs under `artifacts/command-history/build_log/*.log` are local evidence and ignored for future Git additions.
- Existing tracked build logs are preserved; no historical log is deleted or untracked automatically.
- Build output directories remain ignored by root `.gitignore`.
- Change session: `20261228-233934-BOSZM-BUILD-LOG-HYGIENE-01`.

## 9. Home Presentation — triển khai theo phạm vi đã duyệt

- Approval: Bosz duyệt triển khai Home Presentation trong phiên hiện tại.
- Cloud baseline: 3b04bf59335273710e09b8245f00b4e520f259ed.
- Home là trang điều hướng, không chứa nghiệp vụ storage hoặc filesystem.
- Home có thương hiệu BOSZM, menu phụ Cài đặt/Hoạt động và hai nhóm LOCAL/TERMUX.
- Bốn lối vào độc lập: Tệp LOCAL, Phương tiện LOCAL, Tệp TERMUX, Phương tiện TERMUX.
- Mỗi lối vào mở một route/page riêng.
- Các page đích hiện chỉ là placeholder; chưa có storage adapter, permission flow hoặc dữ liệu giả.
- LOCAL và TERMUX tiếp tục giữ ranh giới Storage Domain riêng.
- Source dự kiến: android/app/src/main/java/com/boszm/app/HomeScreen.kt và MainActivity.kt.
- Session: 20261228-235423-BOSZM-HOME-PRESENTATION-01.
- Implementation status: source đã được tạo; build và runtime UI phải được ghi nhận riêng theo output Bosz.

## Home Presentation repair — 20261228-235955-BOSZM-HOME-WEIGHT-FIX-01

- Supersedes: 20261228-235423-BOSZM-HOME-PRESENTATION-01.
- Cloud baseline: aa4e3cc807521681a3514a34e32d48e6785c235e.
- Runtime failure: Kotlin compiler rejected explicit import of Compose layout weight.
- Repair: removed only the invalid import; retained scoped Modifier.weight usages.
- Build result: pending this command execution.

## Home Presentation repair — 20261228-235900-BOSZM-HOME-WEIGHT-FIX-02

- Continues: 20261228-235423-BOSZM-HOME-PRESENTATION-01.
- Supersedes failed repair attempt: 20261228-235955-BOSZM-HOME-WEIGHT-FIX-01.
- Repair: remove invalid explicit Compose layout weight import only.
- Keep existing Modifier.weight calls inside their Row/Column scopes.
- Build result: pending Termux execution output.

## Home Presentation status correction — 20261229-001500-BOSZM-HOME-HEADER-FIX-01

- Cloud baseline: 3c1ab9bc5655f686164febe3b495955742053483.
- Previous Termux build session: 20261229-000003-boszmbuild.
- Previous build output: BUILD_RESULT=PASS, GRADLE_EXIT=0, APK_COUNT=1.
- Home Presentation source status: IMPLEMENTED; build evidence recorded separately.
- Runtime UI status: NOT VERIFIED; no device installation/opening or screenshot evidence recorded.
- Approved header alignment: hamburger menu at upper-left, BOSZM brand adjacent to it.
- This change moves the menu to the left of the brand; menu destinations remain Cài đặt and Hoạt động.
- Rebuild result for this correction: PASS trong phiên `20261229-005940-BOSZM-PROGRESS-BUILD-01`; UI runtime vẫn NOT VERIFIED.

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


## Build runner: tùy chọn cài đặt cập nhật APK

- Session: 20261229-004709-BOSZM-BUILD-INSTALL-FIX-01.
- Phạm vi: bổ sung tùy chọn `--install` cho `tools/BoszMbuild`.
- Luồng: build → xác minh APK → kiểm tra ADB/device → `adb install -r`.
- Chỉ cài khi build và APK verification PASS.
- Yêu cầu đúng một thiết bị ADB ở trạng thái `device`.
- Không tự cài ADB, không tự gỡ ứng dụng khi chữ ký không tương thích.
- `-r` yêu cầu cập nhật và giữ dữ liệu ứng dụng hiện có.
- Build result và install result được báo cáo độc lập.
- Runtime implementation status: chờ output Termux.


## Build runner execution — 20261229-005300-BOSZM-BUILD-RUN-01

- Mode: build thông thường, không yêu cầu cài APK.
- Execution status: FAIL.
- Runner exit: 3.
- BUILD_RESULT: UNKNOWN.
- INSTALL_RESULT: UNKNOWN.
- Install execution: NOT REQUESTED.
- Full runner output: None/tmp/BoszM/20261229-005300-BOSZM-BUILD-RUN-01/build-runner.output.


## Build project path correction — 20261229-005432-BOSZM-BUILD-PROJECT-FIX-01

- Continues: 20261229-005300-BOSZM-BUILD-RUN-01.
- Root cause: runner mặc định tìm Gradle settings tại Source root.
- Android Gradle project thực tế: android/.
- Repair: gọi runner với --project android/.
- Execution status: PASS.
- Runner exit: 0.
- BUILD_RESULT: PASS.
- GRADLE_EXIT: 0.
- APK_COUNT: 1.
- AAB_COUNT: 0.
- INSTALL_RESULT: NOT_REQUESTED.
- INSTALL_EXIT: 0.
- Install execution: NOT REQUESTED.
- Output: None/tmp/BoszM/20261229-005432-BOSZM-BUILD-PROJECT-FIX-01/build-runner.output.


## Progress correction and build — 20261229-005940-BOSZM-PROGRESS-BUILD-01

- Corrected stale overview to reflect the existing production Android project.
- App Foundation and Home Presentation source are recorded as created.
- Domain Core implementation and LOCAL/TERMUX storage adapters remain incomplete.
- Build project: android/.
- Execution status: PASS.
- Runner exit: 0.
- BUILD_RESULT: PASS.
- GRADLE_EXIT: 0.
- APK_COUNT: 1.
- AAB_COUNT: 0.
- INSTALL_RESULT: NOT_REQUESTED.
- INSTALL_EXIT: 0.
- Install execution: NOT REQUESTED.
- Output: None/tmp/BoszM/20261229-005940-BOSZM-PROGRESS-BUILD-01/build-runner.output.


## Hồ sơ build production — 20261229-010208-BOSZM-PROGRESS-BUILD-RECORD-FIX-01

- Build session: `20261229-005940-BOSZM-PROGRESS-BUILD-01`.
- Build result: PASS.
- Gradle exit: 0.
- APK count: 1; AAB count: 0.
- APK alignment và signature verification: PASS.
- Install: NOT REQUESTED.
- UI runtime: NOT VERIFIED.
- Command-history build: `artifacts/command-history/20261229-005940-BOSZM-PROGRESS-BUILD-01.md`.
- Hồ sơ được đồng bộ trạng thái sau khi nhận output Termux.


## Home runtime installation — 20261229-010639-BOSZM-HOME-INSTALL-01

- Completed: 2026-12-29T01:06:59+07:00.
- Build result: PASS.
- Install result: PASS.
- Home launch result: PASS.
- Runner exit: 0.
- Home launch exit: 0.
- Package: com.boszm.
- Runtime UI visual inspection: NOT VERIFIED; cần đối chiếu màn hình thực tế.
- Command history: artifacts/command-history/20261229-010639-BOSZM-HOME-INSTALL-01.md.


## Home system bars insets repair — 20261229-071638-BOSZM-HOME-INSETS-FIX-01

- Root cause from Cloud source: MainActivity chưa áp dụng system window insets cho NavHost.
- Repair: Surface phủ nền toàn màn hình; Box.safeDrawingPadding() giới hạn vùng nội dung an toàn.
- Status bar và navigation bar không bị ẩn.
- Build result: PASS.
- Install result: PASS.
- Home launch result: PASS.
- Runner exit: 0.
- Home launch exit: 0.
- Runtime visual inspection: chờ ảnh màn hình sau cập nhật.
- Source: android/app/src/main/java/com/boszm/app/MainActivity.kt.
- Command history: artifacts/command-history/20261229-071638-BOSZM-HOME-INSETS-FIX-01.md.


## Home runtime sign-off — 20261229-072000-BOSZM-PROGRESS-HOME-SIGNOFF-01

- User visual verification: PASS theo xác nhận trực tiếp của Bosz.
- Status bar: nội dung Home không còn chồng lấn đồng hồ, pin và biểu tượng hệ thống.
- Navigation: bốn node Tệp/Phương tiện của LOCAL và TERMUX mở page riêng; Back quay lại Home đạt.
- Build: PASS, phiên `20261229-071638-BOSZM-HOME-INSETS-FIX-01`.
- APK verification: PASS.
- Install/update: PASS.
- Home launch: PASS.
- Insets implementation: `MainActivity.kt` áp dụng `safeDrawingPadding()` ở root NavHost.
- Trạng thái Home: IMPLEMENTED + BUILD PASS + INSTALL PASS + RUNTIME UI PASS.
- Ghi chú: xác nhận này supersedes trạng thái chờ ảnh kiểm tra UI trong mục Home system bars insets repair trước đó.

## Next slice — Tệp LOCAL

- Trạng thái: NOT DESIGNED.
- Bước kế tiếp: thiết kế riêng page Tệp LOCAL và chờ Bosz duyệt.
- Chưa tạo source page hoặc triển khai nghiệp vụ trước khi thiết kế được duyệt.
- Cloud source hiện tại: `:core:domain` và `:core:application` chưa có source nghiệp vụ.
- Không giả lập danh sách tệp, permission, capability, provider availability hoặc kết quả thao tác.
- Giữ nguyên Storage Domain isolation và dependency direction theo Sổ neo đặc tả.
- Home tiếp tục là trang điều hướng; không nhồi nghiệp vụ storage vào Home.
- Command history: `artifacts/command-history/20261229-072000-BOSZM-PROGRESS-HOME-SIGNOFF-01.md`.
- Progress update completed: 2026-12-29T07:24:43+07:00.


## Tệp LOCAL — first vertical slice — 20261229-080000-BOSZM-LOCAL-FILES-IMPLEMENT-01

- Design approval: APPROVED theo xác nhận trực tiếp của Bosz.
- Implementation status: IMPLEMENTED source; build status: PASS.
- Provider đầu tiên: Android Storage Access Framework (SAF), `ACTION_OPEN_DOCUMENT_TREE`.
- Phạm vi quyền: chỉ cây thư mục người dùng chủ động chọn; lưu quyền lâu dài khi provider cấp persistable grant.
- Domain: `:core:domain` định nghĩa LocalStorageEntry, capability model, failure model và LocalStoragePort.
- Application: `:core:application` điều phối GetLocalStorageRoot, ConnectLocalStorage và ListLocalStorageChildren.
- Adapter: Android SAF adapter ở app infrastructure; ContentResolver/Uri/Context không đi vào Domain.
- Presentation: page Tệp LOCAL thay route placeholder; chọn vị trí, hiển thị trạng thái nguồn, duyệt thư mục con, metadata và lỗi.
- Capability: ánh xạ từ flags do DocumentsProvider trả về; không suy rộng capability.
- Giới hạn Android: SAF tree picker không cấp quyền toàn bộ thiết bị; Android 11+ giới hạn root internal volume, root volume đáng tin cậy và Download; Android/data và Android/obb bị chặn.
- Không yêu cầu MANAGE_EXTERNAL_STORAGE.
- Chưa triển khai: create, write, rename, delete, copy, move, mở nội dung tệp, MediaStore và TERMUX.
- Build project: `android/`; task mặc định `:app:assembleDebug`.
- Build result: PASS; runner exit: 0.
- Install: NOT REQUESTED.
- Runtime UI: NOT VERIFIED; cần cài APK và chọn thư mục trên thiết bị.
- Source files: LocalStoragePort.kt, LocalStorageUseCases.kt, AndroidSafLocalStorageAdapter.kt, LocalFilesRoute.kt, MainActivity.kt, app/build.gradle.kts.
- Command history: `artifacts/command-history/20261229-080000-BOSZM-LOCAL-FILES-IMPLEMENT-01.md`.
- Updated: 2026-12-29T07:34:40+07:00.


## Tệp LOCAL — cài APK và mở ứng dụng — 20261229-075756-BOSZM-LOCAL-FILES-INSTALL-01

- Completed: 2026-12-29T07:58:14+07:00.
- Build result: PASS.
- Install result: PASS.
- Runner exit: 0.
- Install mode: `adb install -r`; không gỡ ứng dụng, không xóa dữ liệu hiện có.
- App launch result: PASS.
- Launch exit: 0.
- Runtime SAF interaction: NOT VERIFIED; cần người dùng thao tác chọn thư mục và duyệt nội dung.
- Command history: `artifacts/command-history/20261229-075756-BOSZM-LOCAL-FILES-INSTALL-01.md`.


## Tệp LOCAL — All files access — 20261229-084705-BOSZM-LOCAL-ALL-FILES-01

- Approval: Bosz đã duyệt triển khai cho mục đích sử dụng cá nhân.
- Permission: khai báo `MANAGE_EXTERNAL_STORAGE`; người dùng tự bật trong Android Special app access.
- Provider ưu tiên: Android filesystem trên shared storage khi All files access được cấp.
- Volume discovery: bộ nhớ trong và volume ngoài/SD/USB được Android mount và cấp quyền.
- SAF: giữ adapter cũ làm fallback khi All files access chưa được cấp hoặc không khả dụng.
- Presentation: có nút mở trang quyền đặc biệt, tự tải lại trạng thái khi quay về ứng dụng.
- Domain: giữ nguyên `LocalStoragePort`, resource locator dạng opaque và capability model.
- Security boundary: canonical path containment; không cho phép tham chiếu thoát khỏi volume đã cấp quyền.
- Android boundary: không truy cập dữ liệu riêng app khác trong Android/data; Android/obb và vùng hệ thống tiếp tục bị hạn chế.
- Build result: PASS.
- Build runner exit: 0.
- Install: NOT REQUESTED.
- Runtime permission and filesystem browsing: NOT VERIFIED.
- Source: AndroidManifest.xml, LocalFilesRoute.kt, AndroidLocalStorageAdapter.kt.
- Command history: `artifacts/command-history/20261229-084705-BOSZM-LOCAL-ALL-FILES-01.md`.
- Completed: 2026-12-29T08:47:32+07:00.

## LOCAL APK installation — 20261229-090631-BOSZM-LOCAL-INSTALL-01



- Cloud baseline: 653642f4e1a78f12a13ebf0b4e3a0d437b0ed649.

- APK: android/app/build/outputs/apk/debug/app-debug.apk.

- Install result: PASS.

- Install exit: 0.

- Launch result: PASS.

- Launch exit: 0.

- Runtime permission: NOT VERIFIED.

- Runtime filesystem browsing: NOT VERIFIED.

- Command history: artifacts/command-history/20261229-090631-BOSZM-LOCAL-INSTALL-01.md.


## Tệp LOCAL presentation refinement — 20261229-093954-BOSZM-LOCAL-PRESENTATION-01

- Approval: Bosz đã duyệt.
- Cloud baseline: b50d12682f26fb1c464920f960c4e18f4896a21.
- Phạm vi: header thương hiệu dùng chung trên page, logo quay Home, menu ba chấm cho thao tác phụ, breadcrumb tương tác, sao chép resource address và vị trí tìm kiếm chờ thiết kế.
- Tệp LOCAL: đưa làm mới, trạng thái quyền, cấp quyền All files access và chọn/đổi SAF vào menu ba chấm.
- Breadcrumb: chọn từng ancestor để mở đúng thư mục; copy file URI path hoặc SAF URI nguyên trạng.
- Search: chỉ giữ vị trí giao diện, chưa có truy vấn hoặc lọc dữ liệu.
- Giữ nguyên Domain contracts, storage adapter và permission model.
- Files: LocalFilesRoute.kt, HomeScreen.kt, MainActivity.kt, Progress.md.
- Implementation status: source updated; build/runtime pending Termux output.

## Tệp LOCAL presentation — cài APK và kiểm tra runtime — 20261229-100704-BOSZM-LOCAL-RUNTIME-01

- Cloud baseline: 755bdf626360bd2e8ffa0f98872bd17b1270050c.
- Build result: PASS.
- APK verification: PASS.
- Install/update: PASS; `adb install -r` trả về `Success`.
- App launch: PASS; explicit MainActivity start exit 0.
- UI visual inspection: NOT VERIFIED; cần Bosz đối chiếu trực tiếp trên thiết bị.
- Runtime permission và thao tác duyệt filesystem: NOT VERIFIED.
- Command history: artifacts/command-history/20261229-100704-BOSZM-LOCAL-RUNTIME-01.md.


## Tệp LOCAL menu anchor repair — 20261229-103033-BOSZM-LOCAL-MENU-ANCHOR-01

- Repair: gom nút ba chấm và DropdownMenu vào Box riêng để popup neo theo nút.
- Build result: PASS.
- Build runner exit: 0.
- Install/update: PASS.
- App launch: PASS; exit 0.
- UI visual inspection: PENDING Bosz xác nhận popup trên thiết bị.
- Không thay đổi Domain, storage adapter hoặc permission flow.
- Command history: artifacts/command-history/20261229-103033-BOSZM-LOCAL-MENU-ANCHOR-01.md.


## Tệp LOCAL runtime checkpoint — 20261229-110523-BOSZM-LOCAL-RUNTIME-CHECK-01

- Home UI và popup menu Tệp LOCAL: PASS theo xác nhận trực tiếp của Bosz.
- Build/install sau menu anchor repair: PASS theo output Termux.
- AppOps MANAGE_EXTERNAL_STORAGE: UNKNOWN.
- App launch: PASS.
- Device shell shared-storage listing: đã thu thập; không dùng làm bằng chứng quyền của app.
- App-side filesystem browsing: NOT VERIFIED; chờ Bosz kiểm tra trực tiếp trong page Tệp LOCAL.
- Runtime probe log: None/tmp/BoszM/20261229-110523-BOSZM-LOCAL-RUNTIME-CHECK-01/runtime-probe.log.
- Command history: artifacts/command-history/20261229-110523-BOSZM-LOCAL-RUNTIME-CHECK-01.md.
- Next: xác nhận app nhìn thấy bộ nhớ trong và mở được một thư mục; sau đó thiết kế lát cắt nghiệp vụ kế tiếp.


## Tệp LOCAL — UTF-8 read-only preview — 20261229-LOCAL-TEXT-PREVIEW-01

- Scope: xem trước nội dung tệp UTF-8, chỉ đọc, giới hạn tối đa 1 MiB.
- Domain: bổ sung LocalStorageTextPreview và readTextPreview contract.
- Application: bổ sung ReadLocalTextPreview use case.
- Filesystem provider: kiểm tra All files access, canonical containment, file existence và read permission tại thời điểm đọc.
- SAF provider: kiểm tra persisted read grant, provider/tree identity và metadata trước khi mở stream.
- Text handling: từ chối dữ liệu có dấu hiệu nhị phân hoặc UTF-8 không hợp lệ; không ghi ngược nội dung.
- Presentation: tệp đọc được mở trang xem trước riêng; hỗ trợ chọn văn bản.
- Excluded: write, create, rename, delete, copy, move, MediaStore và TERMUX.
- Build result: PASS.
- Install: PASS.
- Runtime UI: NOT VERIFIED.
- Command history: `artifacts/command-history/20261229-LOCAL-TEXT-PREVIEW-01.md`.
- State: BUILD PASS; INSTALL PASS; RUNTIME UI NOT VERIFIED.


## Build result — 20261229-LOCAL-TEXT-PREVIEW-01

- Completed: 2026-12-29T13:47:33+07:00.
- Build result: PASS.
- Build runner exit: 0.
- Install: NOT REQUESTED.
- Runtime UI: NOT VERIFIED.
- Command history: `artifacts/command-history/20261229-LOCAL-TEXT-PREVIEW-01.md`.


## LOCAL preview — install and launch — 20261229-140900-BOSZM-LOCAL-PREVIEW-INSTALL-01

- Completed: 2026-12-29T14:09:02+07:00.
- Install result: PASS.
- Launch result: PASS.
- Overall: PASS.
- Runtime UI: NOT VERIFIED; cần Bosz thao tác mở tệp và xác nhận.
- Device list: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-140900-BOSZM-LOCAL-PREVIEW-INSTALL-01/adb-devices.log.
- Install log: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-140900-BOSZM-LOCAL-PREVIEW-INSTALL-01/install.log.
- Launch log: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-140900-BOSZM-LOCAL-PREVIEW-INSTALL-01/launch.log.
- Logcat: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-140900-BOSZM-LOCAL-PREVIEW-INSTALL-01/logcat.log.
- Command history: artifacts/command-history/20261229-140900-BOSZM-LOCAL-PREVIEW-INSTALL-01.md.


## e16627e3e4ba28c1444f5028c3aa6abc37a5f6c6 - Thiết kế Reader/Editor cho tệp lớn - 20261229-170052-BOSZM-LARGE-TEXT-DESIGN-01

- Approval: Bosz đã duyệt thiết kế Disk-backed Document Engine.
- Cloud baseline: e16627e3e4ba28c1444f5028c3aa6abc37a5f6c6.
- Local baseline: e16627e3e4ba28c1444f5028c3aa6abc37a5f6c6.
- Design status: APPROVED.
- Implementation status: NOT STARTED.
- Mục tiêu: hỗ trợ đọc và chỉnh sửa văn bản vượt 1 MiB theo dung lượng thực tế của provider; không dùng giới hạn 1 MiB cố định.
- Hiện trạng: ReadLocalTextPreview đang truyền MAX_PREVIEW_BYTES = 1 MiB; LocalTextPreviewReader cấp phát ByteArray(maxBytes + 1) và giải mã thành String.
- Filesystem và SAF adapter cùng gọi bộ đọc giới hạn hiện tại.
- Presentation: LocalTextPreviewRoute đang nằm trong Navigation Compose của MainActivity.
- Chưa có ReaderActivity, EditorActivity hoặc luồng lưu nội dung.
- Domain: LocalStoragePort mới có readTextPreview(reference, maxBytes).
- Chưa có streaming document contract hoặc write contract.
- Dependency hiện có: Compose, Navigation Compose và Kotlin Coroutines.
- Cloud tree chưa có storage test source trong android/src/test hoặc android/src/androidTest.

### Thiết kế đã duyệt

1. Reader task:
   - Mở tệp bằng Android task riêng.
   - Đọc theo chunk/stream, RAM bị giới hạn theo cửa sổ đọc.
   - UTF-8 decoder giữ byte chưa hoàn chỉnh giữa các chunk.
   - Filesystem hỗ trợ đọc theo vị trí khi khả dụng.
   - SAF không được giả định có seek hoặc random access.
   - Phân biệt metadata size Long? với bytes đã đọc; metadata không xác định giữ là unknown.

2. Editor task:
   - Nhấn giữ tệp và chọn Sửa để mở Android task riêng.
   - Dùng document model lưu trên đĩa, định hướng piece-table hoặc cấu trúc tương đương.
   - Không nạp toàn bộ tệp vào một Compose TextField String.
   - Chỉ dựng vùng nội dung cần hiển thị/chỉnh sửa.
   - Nội dung thay đổi lưu vào backing store riêng của ứng dụng.
   - Lưu tệp đích bằng luồng ghi tuần tự.
   - Lưu revision/fingerprint khi mở; trước khi lưu phải đối chiếu trạng thái nguồn và từ chối ghi đè khi phát hiện xung đột.

3. Identity và đồng bộ:
   - Resource key gồm Storage Domain + Provider + Resource Locator.
   - Không dùng tên tệp làm khóa.
   - Mutex theo resource key chỉ tuần tự hóa thao tác nội bộ trong cùng tiến trình.
   - Không tuyên bố Mutex bảo vệ khỏi ứng dụng ngoài hoặc tiến trình khác sửa tệp.
   - Capability và permission phải được xác minh lại tại thời điểm thao tác.

4. Tính toàn vẹn khi lưu:
   - Filesystem: ghi tệp tạm cùng thư mục, đồng bộ dữ liệu và thay thế nguyên tử khi filesystem hỗ trợ.
   - SAF: biểu diễn rõ khả năng thực tế của DocumentProvider.
   - Không giả định SAF có atomic replace hoặc compare-and-swap.
   - Không làm mất bản gốc khi quá trình ghi chưa hoàn tất.
   - Kết quả lưu, xung đột và lỗi provider phải được biểu diễn rõ.

### Thứ tự triển khai

1. Domain contract: streaming read, document metadata/revision và write result.
2. Application use cases: điều phối đọc, chỉnh sửa, lưu và kiểm tra xung đột.
3. Filesystem + SAF adapters: triển khai theo khả năng riêng của provider.
4. Disk-backed Document Engine: chunk index, UTF-8 boundary, viewport và backing store.
5. ReaderActivity: task riêng, đọc tệp lớn.
6. EditorActivity: task riêng, chỉnh sửa và lưu tệp lớn.
7. Kiểm thử contract/provider, build, integrity và runtime trên thiết bị.

### Ranh giới

- Không triển khai TERMUX adapter trong lát cắt này.
- Không thay giới hạn 1 MiB bằng một giới hạn cứng khác.
- Không nạp toàn bộ tệp vào RAM để giả lập hỗ trợ dung lượng lớn.
- Không khẳng định SAF có khả năng nguyên tử hoặc seek nếu provider không cung cấp.
- Giữ invariant P03, P04, P05, P07, P08, P09, P10 trong Sổ neo đặc tả.
- Giữ Storage Domain isolation giữa e16627e3e4ba28c1444f5028c3aa6abc37a5f6c6 và TERMUX.
- Bước tiếp theo: triển khai theo thứ tự trên; build và runtime ghi nhận riêng theo output Termux.
- Command history: artifacts/command-history/20261229-170052-BOSZM-LARGE-TEXT-DESIGN-01.md.
- Updated: 2026-12-29T17:00:52+07:00.

## 20261229-171243-BOSZM-DOMAIN-DOCUMENT-CONTRACT-01 - Domain document contract

- Approval: Bosz đã duyệt lát cắt Domain contract độc lập.
- Cloud baseline: 038c5ebfc9176767efc33424a86df3b492f5db3a.
- Implementation status: IN PROGRESS.
- Slice: tạo LocalDocumentPort cho streaming read, positional read, revision, chunk write, commit và abort.
- LocalStoragePort: giữ nguyên, không sửa.
- Domain dependency: không thêm dependency.
- Android adapter, SAF adapter, Application use cases, UI: chưa triển khai.
- Test source: Cloud baseline chưa có test source; không tự thêm test framework hoặc dependency.
- Storage scope: LOCAL design only; TERMUX adapter không thuộc lát cắt này.
- Files touched: android/core/domain/src/main/kotlin/com/boszm/core/domain/storage/LocalDocumentPort.kt; Progress.md; artifacts/command-history/20261229-171243-BOSZM-DOMAIN-DOCUMENT-CONTRACT-01.md.
- Backup: không tạo; chỉ thêm source file mới và cập nhật Progress được Git theo dõi.
- Temporary output: None/tmp/BoszM/20261229-171243-BOSZM-DOMAIN-DOCUMENT-CONTRACT-01.
- Continues: artifacts/command-history/20261229-170052-BOSZM-LARGE-TEXT-DESIGN-01.md.
- Previous design execution: Bosz đã gửi output xác nhận PASS trong phiên trước.
- Next: triển khai Application use cases sau khi lát cắt Domain được kiểm tra.
- State: GENERATED until Bosz returns execution output.
- Updated: 2026-12-29T17:12:44+07:00.

## 20261229-172648-BOSZM-DOMAIN-OFFSET-FIX-01 - Domain document chunk offset correction

- Approval: Bosz duyệt sửa ngữ nghĩa offset của LocalDocumentReadChunk.
- Cloud baseline: 35eb793e562e4735610550c691645134b52992a9.
- Continues: 20261229-171243-BOSZM-DOMAIN-DOCUMENT-CONTRACT-01.md.
- Previous execution: PASS theo output Termux Bosz đã cung cấp.
- Previous compile/build: NOT VERIFIED.
- Change: đổi totalBytesRead thành startPositionBytes.
- Semantics: vị trí byte tuyệt đối của byte đầu tiên trong chunk; readNext dùng cursor tuần tự, readAt dùng vị trí được yêu cầu.
- Chunk length: xác định bằng bytes.size.
- EOF: tiếp tục biểu diễn bằng endOfDocument.
- Scope: chỉ sửa LocalDocumentPort.kt, Progress.md và tạo CTRL-1 continuation.
- Application, adapters, UI, dependencies và tests: không thay đổi.
- Backup: NOT_REQUIRED; các file nguồn được Git theo dõi.
- Temporary output: None/tmp/BoszM/20261229-172648-BOSZM-DOMAIN-OFFSET-FIX-01.
- State: GENERATED until Bosz returns execution output.
- Updated: 2026-12-29T17:26:48+07:00.

## 20261229-182652-BOSZM-DOMAIN-COMPILE-CTRL1-01 - Domain compile and CTRL-1 correction

- Cloud baseline: c8f0f4134ec1f4bcb7277394c9ec3c821e42d7a3.
- Continues: 20261229-172648-BOSZM-DOMAIN-OFFSET-FIX-01.md.
- Offset correction execution: PASS theo output Termux Bosz cung cấp.
- Cloud sync of offset correction: PASS; source, Progress và history đã được xác nhận trên main.
- Previous CTRL-1 issue: payload có placeholder và temp path không khớp biến mktemp; bản ghi cũ được giữ nguyên.
- Correction: tạo continuation mới, ghi rõ sai lệch hồ sơ và lưu payload thực thi của lượt này.
- Domain compile task: :core:domain:compileKotlin.
- Gradle project root: android/.
- Compile result: PASS.
- Compile exit: 0.
- Build log: None/tmp/BoszM/20261229-182652-BOSZM-DOMAIN-COMPILE-CTRL1-01/domain-compile.log.
- Source files changed: NONE.
- Dependencies installed or changed: NONE.
- Application, adapters, UI: NOT MODIFIED.
- Backup: NOT_REQUIRED; không sửa source.
- Temporary output: None/tmp/BoszM/20261229-182652-BOSZM-DOMAIN-COMPILE-CTRL1-01.
- State: GENERATED until Bosz returns execution output.
- Updated: 2026-12-29T18:27:10+07:00.

## 20261229-190555-BOSZM-APPLICATION-DOCUMENT-USECASES-01 - Application document use cases

- Cloud baseline: 86b69dcba693e7d8918ad5752616ae99d000f134.
- Continues: 20261229-182652-BOSZM-DOMAIN-COMPILE-CTRL1-01.md.
- Scope: thêm Application orchestration cho LocalDocumentPort.
- Source: android/core/application/src/main/kotlin/com/boszm/core/application/storage/LocalDocumentUseCases.kt.
- Use cases: openRead, readNext, readAt, closeRead, beginWrite, writeChunk, commitWrite, abortWrite.
- Session mapping: giữ resource reference theo session ID; chỉ xóa mapping sau close, commit hoặc abort thành công.
- Operation observability: mỗi lần gọi trả operation ID, loại thao tác, resource reference khi biết được và timestamp.
- Validation: maxBytes, positionBytes, offset và length; lỗi đầu vào trả INVALID_ARGUMENT.
- Provider semantics: giữ nguyên result, revision, replacement guarantee và verification từ Domain port.
- Cancellation: không bắt hoặc chuyển đổi CancellationException.
- File size: không đặt giới hạn tổng dung lượng; maxBytes chỉ là giới hạn mỗi chunk do caller yêu cầu.
- Dependencies: không thêm.
- Domain, adapters, UI: không sửa.
- Application compile: PASS; exit 0.
- Build log: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-190555-BOSZM-APPLICATION-DOCUMENT-USECASES-01/application-compile.log.
- Backup: NOT_REQUIRED; chỉ thêm source mới và cập nhật Progress.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-190555-BOSZM-APPLICATION-DOCUMENT-USECASES-01.
- CTRL-1 history: artifacts/command-history/20261229-190555-BOSZM-APPLICATION-DOCUMENT-USECASES-01.md.
- State: GENERATED until Bosz returns execution output.
- Updated: 2026-12-29T19:06:14+07:00.

## 20261229-193104-BOSZM-APPLICATION-CHUNK-LIMIT-FIX-01 - Application read chunk limit correction

- Cloud baseline: a026a44dee6b0d102228bc19d2142b5a266011f9.
- Continues: 20261229-190555-BOSZM-APPLICATION-DOCUMENT-USECASES-01.md.
- Scope: lưu maxChunkBytes cùng resource reference trong read session context.
- readNext và readAt từ chối maxBytes không dương hoặc vượt maxChunkBytes của session bằng INVALID_ARGUMENT.
- Khi session không có mapping trong Application, giữ nguyên quyền phân loại INVALID_SESSION của provider; không tự suy diễn session invalid.
- readAt tiếp tục không thay đổi cursor tuần tự theo Domain contract.
- Không đặt giới hạn tổng dung lượng tệp; giới hạn chỉ áp dụng cho từng chunk.
- Write session và các semantics commit/abort không thay đổi.
- Operation metadata: operation ID, kind, reference khi biết được và timestamps được trả về theo từng lần gọi.
- Durable audit trail: CHƯA TRIỂN KHAI; không tuyên bố P09 hoàn tất chỉ bằng metadata trả về.
- Domain, adapters, UI, dependencies: không sửa.
- Application compile: FAIL; exit 130.
- Build log: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-193104-BOSZM-APPLICATION-CHUNK-LIMIT-FIX-01/application-compile.log.
- Backup: NOT_REQUIRED; chỉ cập nhật source đã được Git theo dõi và Progress.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-193104-BOSZM-APPLICATION-CHUNK-LIMIT-FIX-01.
- CTRL-1 history: artifacts/command-history/20261229-193104-BOSZM-APPLICATION-CHUNK-LIMIT-FIX-01.md.
- State: GENERATED until Bosz returns execution output.
- Updated: 2026-12-29T19:51:43+07:00.

## 20261229-211401-BOSZM-BUILD-RUNNER-01 - BoszM standard build runner

- Cloud baseline: 00b275f2681e397b8d360a40a526df3653f51782.
- Continues: 20261229-193104-BOSZM-APPLICATION-CHUNK-LIMIT-FIX-01.md.
- Scope: chạy build bằng tools/BoszMbuild, không sửa Kotlin, Domain, adapter, UI hoặc dependency.
- Android Gradle project: android/.
- Command: bash BoszM/tools/BoszMbuild --project android/.
- Runner default task: :app:assembleDebug.
- Runner toolchain: JDK 21, Android SDK, AAPT2 override theo runner.
- Runner heartbeat: 5 seconds.
- Build result observed by command: PASS.
- Build exit: 0.
- Runner output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-211401-BOSZM-BUILD-RUNNER-01/build-runner-output.log.
- Full Gradle log: nằm trong artifacts/command-history/build_log/ theo SESSION của runner.
- APK verification: do BoszMbuild thực hiện nếu Gradle build PASS.
- Source code changes: NONE.
- Dependencies changed: NONE.
- Backup: NOT_REQUIRED.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-211401-BOSZM-BUILD-RUNNER-01.
- CTRL-1 history: artifacts/command-history/20261229-211401-BOSZM-BUILD-RUNNER-01.md.
- State: GENERATED until Bosz returns execution output.
- Updated: 2026-12-29T21:14:27+07:00.

## 20261229-211401-BOSZM-BUILD-RUNNER-01 - Execution result continuation

- Continues: 20261229-211401-BOSZM-BUILD-RUNNER-01.
- User-provided Termux output confirms standard build runner completed successfully.
- Build result: PASS; runner exit: 0; Gradle exit: 0.
- APK verification: PASS; APK count: 1.
- APK: android/app/build/outputs/apk/debug/app-debug.apk.
- APK SHA256: 68e69b3ed0ee5fa749908ac8499f2163cdfc5a29c90f46c04c7b9dffae1bd20c.
- Install during that session: NOT_REQUESTED.
- This continuation closes the earlier GENERATED state using the execution output received from Bosz.
- Original CTRL-1 history remains unchanged.

## 20261229-213047-BOSZM-BUILD-INSTALL-UI-01 - Build and install APK for Home UI inspection

- Cloud baseline: 263440f476a5d043c0187a06cadbcb380f8f1406.
- Continues: 20261229-211401-BOSZM-BUILD-RUNNER-01.md.
- Scope: run standard build and request APK installation through BoszMbuild --install.
- Runner command: bash BoszM/tools/BoszMbuild --project android/ --install.
- Build result: PASS.
- Gradle exit: 0.
- APK count: 1.
- APK verification: PASS | /data/data/com.termux/files/home/teen-repo-1/BoszM/android/app/build/outputs/apk/debug/app-debug.apk.
- APK SHA256: 68e69b3ed0ee5fa749908ac8499f2163cdfc5a29c90f46c04c7b9dffae1bd20c.
- Install result: PASS.
- Install exit: 0.
- Runner exit: 0.
- Runner output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-213047-BOSZM-BUILD-INSTALL-UI-01/build-install-output.log.
- UI launch and visual inspection: NOT PERFORMED; awaiting manual device inspection.
- Source code changes: NONE.
- Dependencies changed: NONE.
- Backup: NOT_REQUIRED.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-213047-BOSZM-BUILD-INSTALL-UI-01.
- CTRL-1 history: artifacts/command-history/20261229-213047-BOSZM-BUILD-INSTALL-UI-01.md.
- State: GENERATED until Bosz returns execution output.
- Updated: 2026-12-29T21:31:04+07:00.

## 20261229-213047-BOSZM-BUILD-INSTALL-UI-01 - Execution result continuation

- Continues: 20261229-213047-BOSZM-BUILD-INSTALL-UI-01.
- User-provided Termux output confirms build and APK installation completed successfully.
- Build result: PASS; Gradle exit: 0; APK count: 1.
- APK verification: PASS.
- Install result: PASS; install exit: 0; runner exit: 0.
- APK SHA256: 68e69b3ed0ee5fa749908ac8499f2163cdfc5a29c90f46c04c7b9dffae1bd20c.
- Source and dependencies: NOT MODIFIED.
- UI launch and visual inspection: NOT VERIFIED; runner does not launch the app.
- This continuation closes the previous GENERATED execution state using Bosz-provided output.
- Original CTRL-1 history remains unchanged.
- Updated: 2026-12-29T21:44:55+07:00.

## 20261229-225645-BOSZM-LOCAL-DOCUMENT-ADAPTER-01 - LOCAL document provider adapters

- Continues: 20261229-170052-BOSZM-LARGE-TEXT-DESIGN-01.md.
- Cloud baseline: 87190d4d94d89a6545f84b7578a5c9034d85e953.
- Scope: thêm AndroidLocalDocumentAdapter triển khai LocalDocumentPort cho Storage Domain LOCAL.
- Provider identity: LOCAL/local.filesystem cho file URI; LOCAL/local.saf cho SAF document URI.
- Filesystem: streaming read, positional read, per-session cursor, weak revision fingerprint, sibling staging, checksum verification và POSIX same-directory rename.
- Filesystem commit không fallback sang copy/delete khi atomic rename không thực hiện được.
- SAF: kiểm tra persisted read grant, authority và tree document ID ở từng thao tác; hỗ trợ đọc tuần tự.
- SAF random access: UNSUPPORTED; không giả định DocumentProvider hỗ trợ seek.
- SAF write: UNSUPPORTED cho adapter tổng quát vì chưa chứng minh staging, revision compare và atomic replacement.
- Giới hạn 256 KiB chỉ áp dụng cho từng chunk, không giới hạn tổng dung lượng tài liệu.
- CancellationException được truyền lên; lỗi provider được phân loại theo Domain contract.
- Domain, Application, LocalStoragePort, UI và dependencies: không sửa.
- Build command: bash BoszM/tools/BoszMbuild --project android/.
- Build result observed by command: FAIL; exit 1.
- Build output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-225645-BOSZM-LOCAL-DOCUMENT-ADAPTER-01/build-runner-output.log.
- Backup: NOT_REQUIRED.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-225645-BOSZM-LOCAL-DOCUMENT-ADAPTER-01.
- CTRL-1 history: artifacts/command-history/20261229-225645-BOSZM-LOCAL-DOCUMENT-ADAPTER-01.md.
- Implementation status: adapter source written; runtime behavior NOT VERIFIED.
- State: GENERATED until Bosz returns execution output.
- Updated: 2026-12-29T22:57:11+07:00.

## 20261229-230126-BOSZM-LOCAL-DOCUMENT-RETURN-FIX-01 - SAF querySafInfo return repair

- Continues: 20261229-225645-BOSZM-LOCAL-DOCUMENT-ADAPTER-01.
- Cloud baseline: 26a795a19cba1eaf9e696bc17c6edf336213e111.
- Failure evidence: Kotlin compiler reported Missing return statement at AndroidLocalDocumentAdapter.kt:847.
- Root cause: querySafInfo() has a block body but cursor.use result was not returned.
- Repair: return cursor.use { ... } so SafInfo is returned from querySafInfo().
- Scope: one-line source correction only.
- Domain, Application, provider behavior, UI and dependencies: unchanged.
- Build command: bash BoszM/tools/BoszMbuild --project android/.
- Build result observed by command: pending.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261229-230126-BOSZM-LOCAL-DOCUMENT-RETURN-FIX-01.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-230126-BOSZM-LOCAL-DOCUMENT-RETURN-FIX-01.
- CTRL-1 history: artifacts/command-history/20261229-230126-BOSZM-LOCAL-DOCUMENT-RETURN-FIX-01.md.
- Runtime behavior: NOT VERIFIED.
- Updated: 2026-12-29T23:01:26+07:00.

## 20261229-231744-BOSZM-LOCAL-WRITE-LIFECYCLE-01 - LOCAL filesystem write lifecycle and commit semantics

- Continues: 20261229-225645-BOSZM-LOCAL-DOCUMENT-ADAPTER-01.
- Cloud baseline: cee6e44b5c49a33568fb48675f4acb0dafceb635.
- Scope: harden filesystem staging lifecycle, write-session synchronization and commit result construction.
- beginWrite: remove staging if opening its output stream fails.
- writeChunk: reject sessions concurrently ended or aborted before writing.
- commitWrite: serialize against abort/write; check expected weak revision; verify staging checksum; calculate post-rename revision before replacement; perform same-directory POSIX rename as final fallible I/O operation.
- Failed commit before replacement: remove session and attempt staging cleanup; report cleanup failure explicitly.
- abortWrite: synchronize session removal and cleanup against concurrent commit/write.
- Filesystem weak revision: include canonical identity path, device, inode, size, mtime and ctime.
- Revision remains WEAK; this is not an atomic compare-and-swap guarantee and does not prove content identity.
- SAF behavior: unchanged; random access and generic write remain UNSUPPORTED.
- Domain, Application, UI and dependencies: unchanged.
- Build command: bash BoszM/tools/BoszMbuild --project android/.
- Build result: PASS.
- Build exit: 0.
- Build output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-231744-BOSZM-LOCAL-WRITE-LIFECYCLE-01/build-runner-output.log.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261229-231744-BOSZM-LOCAL-WRITE-LIFECYCLE-01.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-231744-BOSZM-LOCAL-WRITE-LIFECYCLE-01.
- CTRL-1 history: artifacts/command-history/20261229-231744-BOSZM-LOCAL-WRITE-LIFECYCLE-01.md.
- Runtime behavior: NOT VERIFIED.
- Knowledge files and anchor document: content unavailable in assistant context; not claimed as reviewed.
- Updated: 2026-12-29T23:18:21+07:00.

## 20261229-234142-BOSZM-APP-COMPOSITION-LOCAL-DOCUMENT-01 - App composition for LOCAL document use cases

- Cloud baseline: fdd5e0f6545ebd964353a88904e3ed268aad394a.
- Continues: 20261229-231744-BOSZM-LOCAL-WRITE-LIFECYCLE-01.
- Approved scope: connect LOCAL Android document adapter and Application use cases at App composition root.
- Added: android/app/src/main/java/com/boszm/app/BoszMAppContainer.kt.
- Composition: AndroidLocalDocumentAdapter is constructed with applicationContext; LocalDocumentUseCases receives it through the Domain LocalDocumentPort contract.
- Lifecycle: MainActivity retains one BoszMAppContainer instance through Compose remember.
- Presentation wiring: LocalFilesRoute receives LocalDocumentUseCases from MainActivity navigation composition.
- Existing LocalStoragePort listing and legacy preview navigation remain unchanged.
- Reader/Editor UI, Document Engine, Domain, Application, adapter behavior and dependencies: NOT MODIFIED.
- No dependency added.
- Build command: bash BoszM/tools/BoszMbuild --project android/.
- Build result: PASS.
- Build exit: 0.
- Build output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-234142-BOSZM-APP-COMPOSITION-LOCAL-DOCUMENT-01/build-runner-output.log.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261229-234142-BOSZM-APP-COMPOSITION-LOCAL-DOCUMENT-01.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-234142-BOSZM-APP-COMPOSITION-LOCAL-DOCUMENT-01.
- CTRL-1 history: artifacts/command-history/20261229-234142-BOSZM-APP-COMPOSITION-LOCAL-DOCUMENT-01.md.
- Adapter runtime and document operations: NOT VERIFIED.
- Updated: 2026-12-29T23:42:18+07:00.

## 20261229-234452-BOSZM-LOCAL-FILES-UI-RESTORE-01 - Restore LocalFilesRoute UI regressions

- Cloud baseline: 6bb4e32ca34c568447928a0f5932716bdcf90fcd.
- Continues: 20261229-234142-BOSZM-APP-COMPOSITION-LOCAL-DOCUMENT-01.
- Cause: previous full-file route replacement unintentionally removed existing breadcrumb navigation, search presentation, content heading and blank-name fallback.
- Restored: breadcrumb click navigation, search presentation, content heading, loading context and blank-name fallback.
- Preserved: LocalDocumentUseCases injection and App composition wiring.
- Reader/Editor, Domain, Application, adapter behavior and dependencies: unchanged.
- Build result: FAIL.
- Build exit: 1.
- Build output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-234452-BOSZM-LOCAL-FILES-UI-RESTORE-01/build-runner-output.log.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261229-234452-BOSZM-LOCAL-FILES-UI-RESTORE-01.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-234452-BOSZM-LOCAL-FILES-UI-RESTORE-01.
- CTRL-1 history: artifacts/command-history/20261229-234452-BOSZM-LOCAL-FILES-UI-RESTORE-01.md.
- Runtime UI behavior: NOT VERIFIED.
- Updated: 2026-12-29T23:45:17+07:00.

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

- Updated: 2026-12-30T00:05:01+07:00.

## 20261230-000430-BOSZM-LOCAL-FILES-UI-RESTORE-FIX-01 - Repair Lát 2 LocalFilesRoute UI

- Cloud baseline: 2f3ea74cdfdee0634744e1cbec01d15c29dd4329.
- Recovery source: fdd5e0f6545ebd964353a88904e3ed268aad394a, LocalFilesRoute.kt trước lần phục hồi UI lỗi.
- Continues: 20261229-234452-BOSZM-LOCAL-FILES-UI-RESTORE-01.
- Root cause: Perl substitution dùng s/// không có /e; biểu thức nối chuỗi Kotlin bị ghi nguyên văn vào source.
- Repair: phục hồi LocalFilesRoute từ recovery source sạch; gắn lại LocalDocumentUseCases import và parameter bằng awk.
- Restored: breadcrumb click navigation, search presentation, content heading, contextual loading text và blank display-name fallback.
- Preserved: App composition, BoszMAppContainer và MainActivity wiring.
- Domain, Application, adapters, Reader/Editor engine và dependencies: unchanged.
- Build command: bash BoszM/tools/BoszMbuild --project android/.
- Build result: PASS.
- Build exit: 0.
- Build output: /data/data/com.termux/files/home/None/tmp/BoszM/20261230-000430-BOSZM-LOCAL-FILES-UI-RESTORE-FIX-01/build-runner-output.log.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261230-000430-BOSZM-LOCAL-FILES-UI-RESTORE-FIX-01.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261230-000430-BOSZM-LOCAL-FILES-UI-RESTORE-FIX-01.
- CTRL-1 history: artifacts/command-history/20261230-000430-BOSZM-LOCAL-FILES-UI-RESTORE-FIX-01.md.
- Runtime UI behavior: NOT VERIFIED.
- Updated: 2026-12-30T00:05:01+07:00.

## 20261230-003555-BOSZM-DOCUMENT-ENGINE-01 - Disk-backed Document Engine

- Approval: Bosz duyệt bắt đầu Lát 3.
- Cloud baseline: 118f74dff2659a45d372191c32bd98774c287438.
- Continues: 20261229-170052-BOSZM-LARGE-TEXT-DESIGN-01.
- Previous CTRL-1: artifacts/command-history/20261230-000430-BOSZM-LOCAL-FILES-UI-RESTORE-FIX-01.md.
- Scope: Application Document Engine, backing-store contract, Android private backing-store adapter và App composition.
- Added: android/core/application/src/main/kotlin/com/boszm/core/application/document/DocumentBackingStore.kt.
- Added: android/core/application/src/main/kotlin/com/boszm/core/application/document/DiskBackedDocumentEngine.kt.
- Added: android/app/src/main/java/com/boszm/app/storage/AndroidDocumentBackingStore.kt.
- Updated: android/app/src/main/java/com/boszm/app/BoszMAppContainer.kt.
- Reader cache: sequential 256 KiB chunks, lazy materialization tới viewport; không giới hạn tổng dung lượng.
- SAF: chỉ dùng readNext; không giả định seek hoặc random access.
- UTF-8: viewport điều chỉnh byte boundary; line index dùng sparse offset theo stride 256.
- Editor model: original store bất biến, additions store riêng, piece-table chỉnh sửa theo byte offset.
- Save path: sequential chunk writes qua LocalDocumentUseCases và expected revision; provider failure được giữ nguyên.
- Backing store: app-private persistent files; ID opaque; cleanup chỉ xóa store được chỉ định, không tự dọn theo tuổi.
- Domain, LocalDocumentPort, AndroidLocalDocumentAdapter, UI và dependencies: unchanged.
- Reader/Editor UI: NOT IMPLEMENTED.
- Session recovery sau process death: NOT IMPLEMENTED; engine sessions hiện nằm trong memory.
- SAF write: vẫn UNSUPPORTED theo adapter hiện tại.
- Build command: bash BoszM/tools/BoszMbuild --project android/.
- Build result: FAIL.
- Build exit: 1.
- Build output: /data/data/com.termux/files/home/None/tmp/BoszM/20261230-003555-BOSZM-DOCUMENT-ENGINE-01/build-runner-output.log.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261230-003555-BOSZM-DOCUMENT-ENGINE-01.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261230-003555-BOSZM-DOCUMENT-ENGINE-01.
- CTRL-1 history: artifacts/command-history/20261230-003555-BOSZM-DOCUMENT-ENGINE-01.md.
- Runtime large-file behavior: NOT VERIFIED.
- Updated: 2026-12-30T00:36:21+07:00.

## 20261230-010044-BOSZM-DOCUMENT-ENGINE-RETURN-FIX-01 - Document Engine compile and append-offset repair

- Continues: 20261230-003555-BOSZM-DOCUMENT-ENGINE-01.
- Supersedes: failed compile and append-offset defects in the previous Document Engine implementation.
- Cloud baseline: e32a616e1858ed0b41dcdf629319d83c20f177bc.
- Root cause 1: readViewport, openEditor and close catch branches omitted return in block-bodied functions, causing Kotlin type inference and missing-return errors.
- Root cause 2: AndroidDocumentBackingStore.append returned resulting file length while PieceTable required the starting offset of appended bytes.
- Repair 1: add return to the three affected catch branches.
- Repair 2: define append return semantics as starting byte offset; adapter captures file length before writing and returns that offset after sync.
- Domain, LocalDocumentPort, LocalDocumentUseCases, SAF behavior, UI and dependencies: unchanged.
- Build command: bash BoszM/tools/BoszMbuild --project android/.
- Build result: PASS.
- Build exit: 0.
- Build output: /data/data/com.termux/files/home/None/tmp/BoszM/20261230-010044-BOSZM-DOCUMENT-ENGINE-RETURN-FIX-01/build-runner-output.log.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261230-010044-BOSZM-DOCUMENT-ENGINE-RETURN-FIX-01.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261230-010044-BOSZM-DOCUMENT-ENGINE-RETURN-FIX-01.
- CTRL-1 history: artifacts/command-history/20261230-010044-BOSZM-DOCUMENT-ENGINE-RETURN-FIX-01.md.
- Runtime large-file behavior: NOT VERIFIED.
- Reader/Editor UI: NOT IMPLEMENTED.
- Updated: 2026-12-30T01:01:15+07:00.

## 20261230-011838-BOSZM-DOCUMENT-APPEND-OFFSET-REPAIR-01 - Android backing-store append offset repair

- Continues: 20261230-010044-BOSZM-DOCUMENT-ENGINE-RETURN-FIX-01.
- Cloud baseline: 8aa62d5ac068fc474c2227ac4b93da28397f0403.
- Cause: previous Perl replacement pattern did not match AndroidDocumentBackingStore.append(); the adapter remained unchanged although the command reported mutation PASS.
- Correction: capture output.length() before writing, seek to that position, write and sync, then return the captured starting offset.
- Contract and PieceTable call site: unchanged; they already define and consume append() as the starting byte offset.
- Scope: AndroidDocumentBackingStore.kt, Progress, CTRL-1 history and standard build only.
- Build result: PASS.
- Build exit: 0.
- Build output: /data/data/com.termux/files/home/None/tmp/BoszM/20261230-011838-BOSZM-DOCUMENT-APPEND-OFFSET-REPAIR-01/build-runner-output.log.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261230-011838-BOSZM-DOCUMENT-APPEND-OFFSET-REPAIR-01.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261230-011838-BOSZM-DOCUMENT-APPEND-OFFSET-REPAIR-01.
- Runtime PieceTable behavior: NOT VERIFIED.
- Updated: 2026-12-30T01:19:04+07:00.

## 20261230-013953-BOSZM-DOCUMENT-REVISION-TEST-01 - Document Engine revision lifecycle and contract tests

- Continues: 20261230-011838-BOSZM-DOCUMENT-APPEND-OFFSET-REPAIR-01.
- Cloud baseline: f0192ea40dd932c02cdfaac21165df720b6b6979.
- Confirmed defect: PieceTable retained the opening revision after a successful save; subsequent saves reused a stale revision.
- Repair: capture the revision used by each save; adopt commit.revisionAfter only after successful commit.
- Failure/conflict: current expected revision remains unchanged.
- Tests added: sequential saves, external revision conflict, UTF-8 replacement boundaries.
- Test and APK build result: FAIL.
- Runner exit: 1.
- Runtime Android/provider behavior: NOT VERIFIED.
- Reader/Editor UI: NOT IMPLEMENTED.
- Backup: /data/data/com.termux/files/home/None/backup/BoszM/20261230-013953-BOSZM-DOCUMENT-REVISION-TEST-01.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261230-013953-BOSZM-DOCUMENT-REVISION-TEST-01.
- CTRL-1 history: artifacts/command-history/20261230-013953-BOSZM-DOCUMENT-REVISION-TEST-01.md.
- Updated: 2026-12-30T01:40:29+07:00.
