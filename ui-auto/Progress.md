# Progress.md — Bản đồ triển khai và khoảng cách kiến trúc `ui-auto`

## 1. Phạm vi hiện trạng

Tài liệu này mô tả cấu trúc source, trách nhiệm module, quan hệ phụ thuộc, phạm vi kiểm thử và trạng thái các giai đoạn triển khai.

Cloud source là căn cứ xác định nội dung và quan hệ phụ thuộc đã được đưa vào repository. Output thực thi Local là căn cứ xác định môi trường, thao tác và kết quả kiểm thử trên thiết bị.

## 2. Cấu trúc source hiện tại

```text
ui-auto/
├── bin/
│   └── ui-auto
├── engine/
│   ├── adapters/
│   │   └── android/
│   │       ├── control.py
│   │       ├── device.py
│   │       ├── runtime_factory.py
│   │       └── yadb.py
│   ├── contracts.py
│   ├── ports.py
│   ├── application.py
│   ├── runtime.py
│   ├── actions.py
│   ├── observation.py
│   ├── flow.py
│   ├── fusion.py
│   ├── navigation.py
│   ├── perception.py
│   ├── reasoning.py
│   ├── verification.py
│   └── observability.py
└── tests/
    ├── test_android_adapters.py
    ├── test_application.py
    ├── test_contracts.py
    ├── test_flow.py
    ├── test_fusion_navigation.py
    ├── test_pipeline.py
    ├── test_ports.py
    ├── test_runtime_injection.py
    ├── test_architecture.py
    └── test_observability.py
```

## 3. Contracts và Ports

### `engine/contracts.py`

Định nghĩa cả dữ liệu nội bộ và public machine-to-machine contracts.

- Dữ liệu nội bộ: `CommandResult`, `Snapshot`, `Node`, `ActionResult`, các enum trạng thái và provenance.
- Public contracts: `Request`, `Response`, `ErrorInfo`, `Evidence`, `ResponseStatus` và `SCHEMA_VERSION`.
- `Request` chuẩn hóa `schema_version`, `request_id`, `operation`, `target` và `options`.
- `ErrorInfo` biểu diễn lỗi có cấu trúc; `Evidence` biểu diễn nguồn và tham chiếu bằng chứng.
- `Response` chuẩn hóa trạng thái, dữ liệu, evidence, error và `duration_ms`; thuộc tính `ok` chỉ true khi status là `verified`.
- `normalize_action_status()` chuyển trạng thái nội bộ sang public status.

Validation JSON tập trung tại `_require_dict()` và `_require_json_value()`: kiểm tra đệ quy dict/list, yêu cầu object key là chuỗi, chỉ chấp nhận giá trị JSON hợp lệ, số thực hữu hạn; từ chối kiểu không hỗ trợ và circular reference. Shared reference không tạo chu trình vẫn hợp lệ.

Các contracts đã có serialize/deserialize qua JSON thực tế trong test. Thin CLI đã tích hợp JSON stdin/stdout, strict request validation, stdout/stderr separation và exit code chuẩn hóa; Stage 6 được nghiệm thu theo bằng chứng Local ghi tại mục Stage 6.

### `engine/ports.py`

Định nghĩa bốn Protocol:

- `DevicePort`: giao tiếp thiết bị mức thấp.
- `ObservationPort`: resolve serial, dump layout, capture screenshot và cleanup.
- `TextInputPort`: nhập và xóa văn bản.
- `ControlPort`: tap, long press, swipe và keyevent.

Các Port biểu diễn capability trung lập; không chứa implementation Android.

## 4. Android adapters và compatibility

- `engine/adapters/android/device.py`: `AdbDevice`, `DeviceError`, giao tiếp ADB.
- `engine/adapters/android/yadb.py`: `YadbProvider`, quan sát UI, screenshot, nhập liệu và cleanup.
- `engine/adapters/android/control.py`: `AdbControlDriver` hiện thực `ControlPort` bằng `adb shell input`; `create_control_driver()` luôn tạo adapter ADB duy nhất.
- `engine/adapters/android/runtime_factory.py`: composition factory tạo `AdbDevice`, `YadbProvider` và `AdbControlDriver`, đóng gói diagnostics Android rồi inject capability vào Runtime.
- `engine/device.py`, `engine/yadb.py`, `engine/control_drivers.py`: compatibility re-export; được giữ lại trong Stage 3.

## 5. Core hiện tại và quan hệ phụ thuộc

### `engine/actions.py` và `engine/observation.py`

`ActionEngine` nhận `TextInputPort` và `ControlPort`; `ObservationManager` nhận `ObservationPort`. Hai module không tự tạo Android implementation.

### `engine/perception.py`, `fusion.py`, `reasoning.py`, `navigation.py`, `verification.py`

Xử lý Snapshot, Node, lựa chọn mục tiêu, điều hướng và xác minh. Không trực tiếp gọi ADB/YADB.

### `engine/flow.py`

- Định nghĩa `FlowRuntimeProtocol` cho các capability Runtime mà Flow engine cần.
- `load_and_validate_flow()` đọc Flow JSON, kiểm tra schema và trả dữ liệu hợp lệ.
- `run_flow()` điều phối các bước qua Protocol, giữ logic Flow có thể tái sử dụng.
- Không sở hữu use case nạp Flow file ở cấp Application; trách nhiệm đó thuộc `UiAutoApplication`.

### `engine/runtime.py`

- Constructor nhận `ObservationPort`, `TextInputPort`, `ControlPort` và diagnostics callback.
- Runtime tự tạo `ObservationManager` và `ActionEngine` từ capability được inject.
- `doctor()` chỉ gọi diagnostics callback.
- Không tự tạo Device/YADB/control driver.
- Import từ Contracts chỉ còn dữ liệu/trạng thái trung lập; không import `ControlDriverType`.
- Không import Android implementation, compatibility modules hoặc platform selection symbols.

### `engine/application.py`

- Định nghĩa `ApplicationRuntimePort`, mở rộng `FlowRuntimeProtocol` với các capability use case cần dùng.
- `UiAutoApplication` nhận Runtime qua constructor injection và điều phối `doctor`, `scan`, `find`, các thao tác tương tác cùng `run_flow_file()`.
- `run_flow_file()` gọi `load_and_validate_flow()` rồi chuyển Flow đã hợp lệ cho `run_flow()`.
- Module không import Android implementation hoặc thực hiện composition nền tảng.

### `bin/ui-auto`

CLI gọi `create_android_runtime(serial=args.serial)` để tạo Android Runtime, bọc Runtime trong `UiAutoApplication`, sau đó ủy quyền các use case cho Application. CLI vẫn giữ `--serial` và `--driver` vì tương thích giao diện; `--driver` chỉ chấp nhận `adb`. Factory không nhận tham số chọn driver và không có backend điều khiển thay thế.

## 6. Đồ thị phụ thuộc thực tế sau Stage 3

```text
bin/ui-auto
    ├── engine.application.UiAutoApplication
    │     ├── ApplicationRuntimePort
    │     └── engine.flow
    │           ├── load_and_validate_flow
    │           └── run_flow
    └── engine.adapters.android.runtime_factory
          ├── AdbDevice
          ├── YadbProvider
          ├── AdbControlDriver
          └── UiAutoRuntime(Ports + diagnostics callback)

engine.application
    ├── Contracts / Selector / ActionResult
    ├── engine.flow (Flow use-case orchestration)
    └── ApplicationRuntimePort
          └── Runtime capabilities

engine.runtime
    ├── Contracts trung lập
    ├── Ports
    ├── ObservationManager
    ├── ActionEngine
    └── Core pipeline

engine.runtime -X-> engine.flow
engine.runtime -X-> Android implementations
engine.runtime -X-> compatibility modules
engine.application -X-> Android implementations
```

## 7. Kiểm thử và phạm vi bao phủ

- `tests/test_ports.py`: kiểm tra Android implementations thỏa các Port.
- `tests/test_android_adapters.py`: kiểm tra identity giữa implementation mới và compatibility exports.
- `tests/test_runtime_injection.py`: fake-Port construction/action/diagnostics; AST import-boundary kiểm tra cả module lẫn symbol bị cấm.
- `tests/test_architecture.py`: kiểm tra chiều phụ thuộc Contracts/Ports/Core và xác nhận Android composition được thực hiện tại `runtime_factory.py`, CLI chỉ ủy quyền qua factory.
- `tests/test_observability.py`: kiểm tra metadata allowlist, logger failure isolation và CLI lifecycle event correlation cùng stdout/stderr separation.
- `tests/test_application.py`: FakeRuntime xác nhận Application nạp Flow file, gọi Flow engine và trả kết quả use case.
- `tests/test_contracts.py`, `test_pipeline.py`, `test_fusion_navigation.py`, `test_flow.py`: regression Contracts, pipeline, fusion/navigation và Flow.

Kiểm thử Runtime bao gồm fake Ports và AST import-boundary, kiểm tra cả module lẫn symbol Android bị cấm.

## 8. Trạng thái các Stage

| Stage | Phạm vi | Trạng thái |
|---|---|---|
| 1 | Extract Ports | PASS |
| 2 | Extract Android Adapters + compatibility wrappers | PASS |
| 3 | Decouple Core from Android | PASS |
| 4 | Extract Application | PASS |
| 5 | Normalize Contracts | PASS |
| 6 | Thin CLI | PASS |
| 7 | Architecture tests | PASS |
| 8 | Lightweight CLI Lifecycle Observability | PASS |
| 9 | Runtime Initialization Observability | PASS |
| 10 | Android control consolidation (ADB-only) | PASS |

## 9. Stage 3 — phạm vi đã thực hiện

1. Constructor injection cho `UiAutoRuntime`: `ObservationPort`, `TextInputPort`, `ControlPort`, diagnostics callback.
2. Runtime tạo `ObservationManager` và `ActionEngine` từ Ports được inject.
3. Android composition factory tạo `AdbDevice`, `YadbProvider`, control driver và diagnostics.
4. `doctor()` trong Runtime ủy quyền diagnostics; chi tiết Android nằm ở factory.
5. CLI chuyển sang Android factory; giữ `--serial`, `--driver`.
6. Giữ compatibility exports.
7. Fake-Port tests và import-boundary test được bổ sung.
8. Regression tests được sử dụng để kiểm tra các ranh giới và hành vi liên quan.

### Ranh giới bảo toàn

- Không chuyển logic nghiệp vụ Core sang Android adapter.
- Không thêm Port không có capability thực.
- Không thay đổi ngữ nghĩa Flow, ActionResult, Verification hoặc hành vi CLI ngoài phần composition.
- Không xóa compatibility wrappers.
- Không thay đổi Contracts máy-máy hoặc triển khai Application Layer.

## 10. Giới hạn và UNKNOWN

- Stage 6 — Thin CLI đã triển khai và nghiệm thu PASS theo bằng chứng Local tại mục Stage 6.
- Chưa có adapter ngoài Android.
- Stage 8 đã có structured lifecycle observability tại CLI; chưa có instrumentation xuyên Interface/Application/Core/Adapters.
- Stage 5, Stage 6 và Stage 7 đã PASS theo phạm vi kiểm thử hiện có.

## 10. Stage 4 — Extract Application

### Phạm vi đã triển khai trong source

1. Thêm `engine/application.py` với `ApplicationRuntimePort` và `UiAutoApplication`.
2. Application nhận Runtime qua constructor injection; không tự tạo Android adapter và không import implementation nền tảng.
3. Application điều phối các use case CLI, bao gồm nạp/kiểm tra Flow file và gọi Flow engine.
4. `engine/flow.py` giữ `FlowRuntimeProtocol`, `load_and_validate_flow()` và `run_flow()`; `engine/runtime.py` không còn `run_flow_file()` và không import Flow.
5. CLI tạo Android Runtime qua `create_android_runtime()`, bọc bằng `UiAutoApplication` và ủy quyền use case.
6. Thêm `tests/test_application.py` để kiểm thử Application-owned Flow file loading/execution bằng FakeRuntime.

### Trạng thái kiểm thử

- Kiểm thử Application đã xác nhận việc nạp Flow file và điều phối thực thi qua FakeRuntime.
- Kiểm thử cú pháp và CLI đã được thực hiện trong quá trình nghiệm thu.
- Chi tiết môi trường, thao tác sửa quyền file và lịch sử đồng bộ không thuộc hồ sơ kiến trúc.

### Ranh giới bảo toàn

- Không chuyển logic Flow engine vào Application; Application điều phối, Flow engine giữ validation và execution.
- Không đưa Android composition vào Application.
- Không thay đổi hành vi CLI ngoài việc ủy quyền use case qua Application.
- Stage 5–7 đã PASS theo phạm vi triển khai và kiểm thử hiện có; điều này không đồng nghĩa toàn bộ kiến trúc đích đã hoàn thành.

## Stage 5 — Normalize Contracts

### Phạm vi đã triển khai trong source

1. Bổ sung public `Request`, `Response`, `ErrorInfo`, `Evidence` và `ResponseStatus`, dùng `SCHEMA_VERSION = "1.0"`.
2. Chuẩn hóa các trường Request: `schema_version`, `request_id`, `operation`, `target`, `options`.
3. Chuẩn hóa Response gồm `request_id`, `status`, `schema_version`, `data`, `evidence`, `error`, `duration_ms` và `ok`.
4. Giữ quy tắc `ok` chỉ true khi status là `verified`; Response `verified` bắt buộc có Evidence và không được kèm Error.
5. Bổ sung `normalize_action_status()` để chuyển enum trạng thái nội bộ sang public status.
6. Bổ sung strict JSON validation đệ quy cho các payload dict/list: key object phải là chuỗi; số thực phải hữu hạn; từ chối kiểu không biểu diễn được bằng JSON và circular reference; chấp nhận shared reference không tạo chu trình.
7. Chuyển Request/Response round-trip tests sang serialize/deserialize JSON thực tế bằng `json.dumps(..., allow_nan=False)` và `json.loads(...)`.

### Trạng thái kiểm thử

- Kiểm thử Contracts: **45 passed**.
- Toàn bộ test suite tại thời điểm nghiệm thu Stage 5: **60 passed**.
- Các test xác nhận JSON round-trip, strict validation, trạng thái Response và quy tắc Evidence.

### Ranh giới bảo toàn

- Không thay đổi ngữ nghĩa `verified` và `ok`.
- Không trộn trạng thái nội bộ `ActionStatus` với public `ResponseStatus`.
- Không coi việc hoàn thiện Contracts là hoàn thiện Thin CLI.
- JSON stdin/stdout, stdout/stderr separation và exit code chuẩn hóa vẫn thuộc Stage 6.

## Stage 6 — Thin CLI

### Phạm vi đã triển khai trong source

1. CLI hỗ trợ chế độ machine interface qua `--json-stdin`, nhận một JSON request từ stdin.
2. Strict JSON parser từ chối duplicate keys và giá trị số không hữu hạn.
3. Request được kiểm tra schema, operation, target và options trước khi tạo Android Runtime.
4. Application dispatch các operation được hỗ trợ; CLI chuyển kết quả thành public Response contract.
5. stdout chỉ xuất một JSON object trên một dòng; chẩn đoán được đưa qua stderr.
6. Exit code được chuẩn hóa theo kết quả: `0` verified, `1` failed, `2` rejected/invalid request, `3` policy rejected, `4` unknown, `5` executed but unverified, `6` adapter/environment failure.
7. Legacy CLI tiếp tục được giữ lại.
8. `tests/test_cli.py` kiểm thử contract output, status/exit mapping, strict JSON rejection, validation trước runtime creation, ambiguous target và legacy CLI.

### Trạng thái kiểm thử

- CLI-focused tests: **17 passed**.
- Toàn bộ test suite tại thời điểm nghiệm thu Stage 6: **77 passed**.
- Kiểm thử bao phủ JSON stdin/stdout, strict parsing, validation trước runtime creation, status/exit mapping và legacy CLI.
- Điều kiện import khi chạy test: working directory tại Source root và `PYTHONPATH` trỏ tới Source root.

### Ranh giới bảo toàn

- Không thay đổi Contracts đã chuẩn hóa ở Stage 5.
- Không đưa logic nghiệp vụ vào CLI; CLI chỉ tiếp nhận, validate, dispatch và serialize kết quả qua Application.
- Không xóa hoặc thay thế legacy CLI.
- Stage 7 — Architecture tests đã PASS; phạm vi và kết quả được ghi tại mục Stage 7.
- PASS của Stage 6 không đồng nghĩa toàn bộ kiến trúc đích đã hoàn thành.

## Stage 7 — Architecture tests

### Phạm vi kiểm thử

1. `contracts.py` không phụ thuộc ngược vào module `engine`.
2. `ports.py` không phụ thuộc Android adapters hoặc compatibility implementations.
3. Core và Application không import Android implementations hoặc compatibility wrappers.
4. Android composition root khởi tạo Android adapters và `UiAutoRuntime` tại `engine/adapters/android/runtime_factory.py`.
5. CLI gọi `create_android_runtime()` qua factory, không tự khởi tạo Android implementations.

### Trạng thái

- Architecture tests: **4 passed**.
- Toàn bộ test suite: **81 passed**.
- Test composition xác nhận `runtime_factory.py` sở hữu Android composition; CLI chỉ ủy quyền qua factory.
- Stage 7: **PASS**.

## Stage 8 — Lightweight CLI Lifecycle Observability

### Phạm vi đã triển khai trong source

1. Thêm `engine/observability.py` với `ObservabilityEvent` và `StderrEventLogger`.
2. Logger xuất structured JSONL qua stderr, dùng UTC timestamp và duration đo bằng monotonic clock tại CLI.
3. Metadata được giới hạn bởi allowlist: `operation`, `status`, `stage`, `error_code`, `exit_code`.
4. `UI_AUTO_LOG_LEVEL` hỗ trợ `off`, `error`, `info`; mặc định `info`.
5. CLI ghi nhận request lifecycle gồm tiếp nhận, từ chối, bắt đầu, hoàn thành/thất bại và phát Response.
6. Logger failure được cô lập, không làm thay đổi kết quả tác vụ hoặc exit code.
7. stdout giữ JSON Response; stderr chứa event observability.
8. Bổ sung `tests/test_observability.py` cho metadata allowlist, logger failure isolation và lifecycle correlation.

### Trạng thái kiểm thử

- Toàn bộ test suite Local: **84 passed** theo output nghiệm thu đã cung cấp.
- Stage 8: **PASS** trong phạm vi CLI lifecycle observability đã triển khai.

### Giới hạn và ranh giới

- `operation_started` được phát sau khi Android Runtime khởi tạo; thời gian khởi tạo chưa có event riêng.
- `request_id` chưa có validation/redaction độc lập; allowlist chỉ giới hạn metadata.
- Chưa có instrumentation xuyên Application/Core/Adapters hoặc distributed tracing.
- Test dùng FakeRuntime; chưa xác nhận logger trên Android runtime thực của thiết bị.
- Stage 8 không đồng nghĩa toàn bộ kiến trúc Observability đích đã hoàn thành.

### Quy tắc duy trì hồ sơ

Hai sổ chỉ chứa thông tin kiến trúc và mô tả kỹ thuật. Không ghi commit SHA, HEAD SHA, blob SHA, file hash hoặc mã định danh Git có thể thay đổi sau mỗi lần cập nhật/push. Ghi trạng thái Stage, phạm vi và kết quả kiểm thử cần thiết; không ghi nhật ký thao tác, output thô hoặc lịch sử đồng bộ. Quy tắc đầy đủ được định nghĩa trong `Anchor.md`.


## Stage 9 — Runtime Initialization Observability

### Phạm vi đã triển khai trong source

1. CLI phát `runtime_initialization_started` ngay trước khi gọi `_create_android_runtime()`.
2. Khi khởi tạo thành công, phát `runtime_initialization_completed`.
3. Khi khởi tạo thất bại, phát `runtime_initialization_failed` với severity error.
4. Đo riêng `duration_ms` của giai đoạn khởi tạo bằng monotonic clock.
5. `operation_started` chỉ phát sau khi Android Runtime sẵn sàng.
6. Khi khởi tạo thất bại, giữ luồng `operation_failed` và JSON Response hiện có.
7. Logger failure không làm thay đổi kết quả tác vụ hoặc exit code.
8. Không thay đổi Contracts, exit code, legacy CLI hoặc ranh giới kiến trúc.

### Trạng thái kiểm thử

- `tests/test_observability.py`: **5 passed**.
- Toàn bộ test suite Local: **86 passed**.
- Cả hai lượt kiểm thử có exit code `0`.
- Stage 9: **PASS** theo bằng chứng Local do người dùng cung cấp.

### Giới hạn và ranh giới

- Kiểm thử dùng FakeRuntime; chưa xác nhận logger và quá trình khởi tạo trên Android Runtime thực của thiết bị.
- `request_id` chưa có validation/redaction độc lập; metadata vẫn được giới hạn bằng allowlist.
- Chưa có instrumentation xuyên Application/Core/Adapters hoặc distributed tracing.
- Stage 9 chỉ tách thời lượng khởi tạo Runtime khỏi thời lượng operation; không mở rộng thành observability xuyên tầng.


## 11. Nguyên tắc bằng chứng

Cloud source xác nhận nội dung và quan hệ phụ thuộc đã có trong repository. Output Termux do người dùng gửi xác nhận môi trường, thao tác và kết quả kiểm thử Local.

Khi hai nguồn mâu thuẫn, ghi nhận riêng và xác minh tại đúng điểm mâu thuẫn; không dùng một nguồn thay thế nguồn còn lại.

## Stage 10 — Android control consolidation

### Quyết định kiến trúc
- Android sử dụng ADB (`adb shell input`) làm control backend duy nhất.
- YADB tiếp tục đảm nhiệm UI hierarchy, screenshot, nhập văn bản và xóa văn bản.
- `ControlPort` vẫn là hợp đồng trung lập; Android composition inject ADB control implementation.
- Không có fallback ngầm hoặc nhánh điều khiển thay thế.
- Việc loại bỏ adapter khỏi source không đồng nghĩa gỡ package Python toàn cục khỏi Termux.

### Bằng chứng nền ADB và YADB
- ADB host version từng được khảo sát: `1.0.41`, Android Debug Bridge `37.0.0p1-android-tools`.
- `adb shell input` help đã xác nhận các nhóm thao tác `text`, `keyevent`, `tap`, `swipe`, `draganddrop`, `press`, `roll`, `motionevent`, `scroll` và `keycombination`. Đây là bằng chứng help output, không phải kiểm chứng thực thi từng lệnh.
- Serial thiết bị đã xác minh trong probe trước: `192.168.1.132:5555`. Không tự chọn thiết bị unauthorized.
- YADB được dùng cho UI hierarchy XML, screenshot, pull/cleanup và text input/clear text theo adapter hiện tại.
- YADB và ADB có trách nhiệm tách biệt: YADB quan sát/nhập liệu; ADB phát hành thao tác điều khiển.

### Quy tắc thực thi và xác minh
1. YADB thu thập XML/PNG và gắn provenance cho dữ liệu quan sát.
2. Perception xử lý dữ liệu quan sát để tạo ứng viên Node/bằng chứng thị giác.
3. Reasoning/fusion đánh giá ứng viên; không suy diễn OCR Node là clickable.
4. ADB phát hành tap, long-press, swipe và keyevent qua `ControlPort`; text input tiếp tục đi qua YADB.
5. Observation sau hành động và Verification đánh giá hậu điều kiện. Gửi lệnh thành công chỉ là `EXECUTED_UNVERIFIED`, không tự nâng thành `VERIFIED`.

### Trạng thái nghiệm thu
- Stage 10: **PASS** theo bằng chứng Local do Bosz cung cấp.
- Toàn bộ test suite tại Source root: **93 passed**, exit code `0`.
- Quét source Python và Markdown không còn tham chiếu `ui2` hoặc `uiautomator2`.
- `git diff --check`: exit code `0`.
- Android control chỉ có `AdbControlDriver`; `runtime_factory.py` inject adapter này vào `ControlPort`. CLI giữ `--driver` để tương thích nhưng chỉ chấp nhận `adb`; factory chỉ nhận `serial`.
- YADB tiếp tục đảm nhiệm quan sát UI, screenshot và nhập/xóa văn bản; ADB đảm nhiệm tap, long-press, swipe và keyevent.
- Gửi lệnh thành công không tự chứng minh mục tiêu hoàn tất; chỉ nâng thành `VERIFIED` khi có bằng chứng hậu điều kiện.
- Kết quả kiểm thử là bằng chứng Local; Cloud source chỉ phản ánh hồ sơ sau khi Bosz đồng bộ Local lên repository.

<!-- TEMP-STAGE-11-ANCHOR:BEGIN -->
## TEMP — Stage 11: Runtime Intelligence & Quality Validation

**Session:** `stage-11-1-20261221T123051-27116`
**Trạng thái:** Đang khảo sát 11.1; chưa có kết luận nghiệm thu.
**Phạm vi:** Kiểm chứng runtime và chất lượng bằng bằng chứng Local. Không tự mở rộng backend, dependency, Contracts hoặc hành vi UI.

### Mục tiêu
Đánh giá hệ thống theo 7 trục: hiểu ngữ cảnh, độ chính xác, tốc độ, chất lượng, hiệu quả, độ hoàn thiện giao diện CLI/máy-máy và độ ổn định luồng.

### Các chặng
- **11.1 Runtime Baseline:** Python, dependency, ADB, thiết bị, YADB, CLI, regression baseline.
- **11.2 Observation Integrity:** XML/ảnh, bounds, kích thước/orientation, snapshot ID/timestamp/hash, cleanup và lỗi capture.
- **11.3 Context & Reasoning Accuracy:** tiếng Việt có/không dấu, selector đa thuộc tính, phần tử trùng, OCR-only, snapshot cũ và vùng cuộn.
- **11.4 Execution & Verification Integrity:** phân vai YADB/ADB, hậu điều kiện, trạng thái EXECUTED_UNVERIFIED/VERIFIED, chống retry mù.
- **11.5 Performance & Efficiency:** đo P50/P95, thời gian từng tầng, capture/retry và tài nguyên nếu đo được.
- **11.6 Resilience & Recovery:** mất ADB, YADB timeout, snapshot lỗi, mục tiêu biến mất, timeout và Flow bị gián đoạn.
- **11.7 Acceptance & Optimization Decision:** tổng hợp PASS/FAIL/UNKNOWN, nguyên nhân gốc và quyết định tối ưu dựa trên số đo.

### Ranh giới an toàn
- 11.1 chỉ khảo sát và chạy regression test; không gửi thao tác UI.
- Không cài đặt hoặc nâng cấp package.
- Không thay đổi source, Contracts, dependency hay kiến trúc trong các bước kiểm chứng nếu chưa có phê duyệt riêng.
- Mọi thử nghiệm có tác dụng phụ trên thiết bị phải được tách riêng và xin duyệt trước.
- Không suy ra VERIFIED chỉ từ việc lệnh ADB trả mã 0.
- Khi chặng hoàn tất, thay khối TEMP này bằng kết luận kỹ thuật có bằng chứng; không giữ nhật ký lệnh hoặc output thô trong hồ sơ kiến trúc.

### Điểm dừng hiện tại
Đang thực hiện **11.1 Runtime Baseline**. Chờ output Local để phân loại PASS/FAIL/UNKNOWN và xác định bước tiếp theo.
<!-- TEMP-STAGE-11-ANCHOR:END -->
