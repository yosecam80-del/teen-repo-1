# BoszM Progress

## 1. Trạng thái hiện tại

- Trạng thái khởi tạo Local: PASS
- Đồng bộ Cloud: PASS tại baseline đã xác nhận bên dưới.
- Source root: `BoszM/`
- Cloud repository: `yosecam80-del/teen-repo-1`
- Cloud branch: `main`
- Cloud baseline commit: `f1125f10eb0b3091cc00502d5ae47389c1a34e18`
- Cloud tree: có Progress, build runner, command-history và AndroidX temporary smoke lab.
- Source implementation: CHƯA KHỞI TẠO
- Android build runner: ĐÃ ĐỒNG BỘ CLOUD; prerequisite check PASS; smoke lab đang được kiểm thử.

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
- Tạo runner độc lập `tools/BoszMbuild` tại Local.

### Đang thực hiện
- Đã xác nhận prerequisite check PASS; đang xử lý lỗi tương thích compileSdk của AndroidX stack lab.
- Production source chưa khởi tạo; Gradle project hiện tại chỉ là smoke lab tạm.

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
- Build runner: `tools/BoszMbuild --project <lab-path>`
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
- Build runner: `tools/BoszMbuild --project <lab-path>`.
- Status: RETRY IN PROGRESS; await runtime output.
- Production source: untouched.

## AndroidX Stack Smoke Retry Result

- Session: `20261228-171500-androidx-stack-smoke-retry`
- Runner exit: `1`
- Log: `/data/data/com.termux/files/home/None/tmp/BoszM/20261228-171500-androidx-stack-smoke-retry/runner-output.log`
- Status: FAIL; awaiting diagnosis from runtime log.
- Command-history: `artifacts/command-history/20261228-171500-ANDROIDX-STACK-SMOKE-02.md`

## AndroidX Stack Smoke Minor API Retry

- Session: `20261228-172500-androidx-stack-minor-api-retry`
- Previous retry: `20261228-171500-androidx-stack-smoke-retry` (FAIL: compileSdk 37.0 below AndroidX minimum 37.1).
- Cloud baseline: `ac489bf34071ec66a59dacfea92bd3ba0abcbd0c`.
- Repair: AGP compileSdk release(37), minorApiLevel 2; no dependency version changes.
- Build runner: `tools/BoszMbuild --project <lab-path>`.
- Status: RETRY IN PROGRESS.
- Production source: untouched.

## AndroidX Stack Smoke Minor API Retry Result

- Session: `20261228-172500-androidx-stack-minor-api-retry`
- Runner exit observed: `0`
- Log: `/data/data/com.termux/files/home/None/tmp/BoszM/20261228-172500-androidx-stack-minor-api-retry/runner-output.log`
- Status: PASS; Bosz output confirmed Gradle BUILD_RESULT=PASS, one debug APK, zipalign and apksigner verification.
- Command-history: `artifacts/command-history/20261228-172500-ANDROIDX-STACK-SMOKE-03.md`

## Git Hygiene: Ignore Generated Build State

- Session: `20261228-213000-GIT-HYGIENE-01`
- Cloud baseline: `yosecam80-del/teen-repo-1`, branch `main`, commit `ac489bf34071ec66a59dacfea92bd3ba0abcbd0c`.
- Added Git-root `.gitignore` for Gradle, Android build outputs, Kotlin caches, IDE metadata and OS metadata.
- Untracked generated cache/build paths under the AndroidX smoke lab using `git rm --cached`.
- Local cache, APK and build output bytes are preserved; no generated directory was deleted.
- Smoke lab Gradle configuration and Kotlin source remain tracked.
- Runtime status: PASS; Bosz output confirmed Git hygiene command exit 0.
- Cloud sync: PASS; GitHub API confirmed commit `f1125f10eb0b3091cc00502d5ae47389c1a34e18` on `main`.

## AndroidX Stack Smoke: AGP 9.6 Configuration Retry

- Session: `20261228-212712-ANDROIDX-AGP96-REBUILD-01`
- Cloud baseline: `f1125f10eb0b3091cc00502d5ae47389c1a34e18`.
- Toolchain target: AGP `9.6.0`, Compose Compiler plugin `2.5.0`, Gradle runtime `9.9.4`, JDK runtime `21`.
- Android target: compileSdk API `37`, minor API level `2`; targetSdk `37`.
- Java/Kotlin bytecode target: `17`.
- AndroidX dependency declarations: unchanged.
- Scope: existing temporary smoke lab only; production source untouched.
- Build command: `bash BoszM/tools/BoszMbuild --project <lab-path>`.
- Build log: `/data/data/com.termux/files/home/None/tmp/BoszM/20261228-212712-ANDROIDX-AGP96-REBUILD-01/build-runner-output.log`.
- Runtime result: pending execution output review.
- Command-history: `artifacts/command-history/20261228-212712-ANDROIDX-AGP96-REBUILD-01.md`.

## AndroidX Stack Smoke AGP 9.6 Build Attempt

- Session: `20261228-212712-ANDROIDX-AGP96-REBUILD-01`
- Runner exit observed: `1`
- Build output: `/data/data/com.termux/files/home/None/tmp/BoszM/20261228-212712-ANDROIDX-AGP96-REBUILD-01/build-runner-output.log`
- Status: FAIL; Gradle plugin resolution failed for com.android.application:9.6.0 before compilation. Corrective retry uses 9.6.0-rc01.

## AndroidX Stack Smoke: AGP 9.6.0-rc01 Retry

- Session: `20261228-213627-ANDROIDX-AGP96-RC01-REBUILD-01`
- AGP: `9.6.0-rc01`; Compose plugin: `2.5.0`.
- Gradle runtime: `9.9.4`; JDK runtime: `21`.
- compileSdk: API `37`, minor API level `2`; targetSdk: `37`.
- AndroidX dependency declarations: unchanged.
- Runner exit: `0`.
- Status: `PASS`.
- Build log: `/data/data/com.termux/files/home/None/tmp/BoszM/20261228-213627-ANDROIDX-AGP96-RC01-REBUILD-01/build-runner-output.log`.
- Command-history: `artifacts/command-history/20261228-213627-ANDROIDX-AGP96-RC01-REBUILD-01.md`.
- Scope: temporary smoke lab only; production source untouched.

## Android Build Baseline: Locked Smoke Configuration

- Status: PASS for temporary AndroidX smoke build with AGP `9.6.0-rc01`.
- Compose Compiler plugin: `2.5.0`.
- Gradle runtime: `9.9.4`.
- JDK runtime: `21`.
- Android SDK: `37`, minor API level `2`.
- Build Tools: `37.0.0`.
- compileSdk: API `37`, minor API level `2`.
- targetSdk: `37`.
- minSdk in smoke lab: `24`.
- Java source/target compatibility: `17`.
- Kotlin JVM target: `17`.
- Compose BOM: `2026.12.00`.
- Dependency repositories: Google, Maven Central.
- Gradle repository policy: `FAIL_ON_PROJECT_REPOS`.
- Default build task: `:app:assembleDebug`.

### AndroidX dependencies included in the PASS smoke build

- Compose: UI, Runtime, Foundation, Material, Material3 via Compose BOM.
- UI/platform: Activity Compose `1.13.1`, Core KTX `1.20.0`, AppCompat `1.8.0`.
- Architecture: Lifecycle Runtime KTX, Runtime Compose and ViewModel Compose `2.11.1`; SavedState KTX `1.5.0`.
- Navigation: Navigation Compose `2.10.2`; Navigation3 Runtime/UI `1.2.2`.
- Database: Room3 Runtime `3.0.3`; SQLite, SQLite KTX and SQLite Framework `2.7.1`.
- Storage: DataStore Preferences `1.3.0`.
- Background: Work Runtime KTX `2.12.0`.
- Paging: Paging Runtime and Compose `3.5.3`.
- Security: Security Crypto `1.1.0`.
- Media: Media3 ExoPlayer and UI `1.11.2`.
- System: DocumentFile `1.1.0`, WebKit `1.18.0`, Fragment KTX `1.9.2`, Window `1.5.1`.

### Verification boundary

- PASS means dependency resolution, compilation, APK packaging, zipalign and APK signature verification in the temporary smoke lab.
- It does not establish functional runtime coverage for every declared library.
- Room3 is runtime-only in this smoke lab; DAO/compiler integration is not validated.
- AGP `9.6.0-rc01` is a release candidate, not a stable release.

## Android Build Runner: BoszMbuild

- Runner path: `tools/BoszMbuild`.
- Previous path: `tools/boszm-build.sh` renamed.
- Heartbeat: every 5 seconds while Gradle runs.
- Terminal output: bounded summary and failure context; full Gradle output is not streamed.
- Full build logs: `artifacts/command-history/build_log/<SESSION>.log`.
- Latest upgrade session: `20261228-214836-BOSZMBUILD-UPGRADE-01`.
- Runtime result: `PASS`.
- Runner exit: `0`.
- Command-history: `artifacts/command-history/20261228-214836-BOSZMBUILD-UPGRADE-01.md`.
