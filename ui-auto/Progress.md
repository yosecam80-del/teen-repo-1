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
│   └── verification.py
└── tests/
    ├── test_android_adapters.py
    ├── test_application.py
    ├── test_contracts.py
    ├── test_flow.py
    ├── test_fusion_navigation.py
    ├── test_pipeline.py
    ├── test_ports.py
    └── test_runtime_injection.py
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

Các contracts đã có serialize/deserialize qua JSON thực tế trong test. Việc tích hợp đầy đủ JSON stdin/stdout và exit code ở Thin CLI vẫn là phạm vi riêng, chưa được coi là hoàn thành.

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
- `engine/adapters/android/control.py`: các control driver và `create_control_driver`.
- `engine/adapters/android/runtime_factory.py`: composition factory tạo Device/YADB/control driver, đóng gói diagnostics Android và inject capability vào Runtime.
- `engine/device.py`, `engine/yadb.py`, `engine/control_drivers.py`: compatibility re-export; được giữ lại trong Stage 3.

## 5. Core hiện tại và quan hệ phụ thuộc

### `engine/actions.py` và `engine/observation.py`

`ActionEngine` nhận `TextInputPort` và `ControlPort`; `ObservationManager` nhận `ObservationPort`. Hai module không tự tạo Android implementation.

### `engine/perception.py`, `fusion.py`, `reasoning.py`, `navigation.py`, `verification.py`

Xử lý Snapshot, Node, lựa chọn mục tiêu, điều hướng và xác minh. Không trực tiếp gọi ADB/YADB/UI2.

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

CLI gọi `create_android_runtime(serial=args.serial, driver=args.driver)` để tạo Android Runtime, bọc Runtime trong `UiAutoApplication`, sau đó ủy quyền các use case cho Application. Tham số `--serial`, `--driver` và giao diện lệnh hiện hữu được giữ lại.

## 6. Đồ thị phụ thuộc thực tế sau Stage 3

```text
bin/ui-auto
    ├── engine.contracts.ControlDriverType
    ├── engine.application.UiAutoApplication
    │     ├── ApplicationRuntimePort
    │     └── engine.flow
    │           ├── load_and_validate_flow
    │           └── run_flow
    └── engine.adapters.android.runtime_factory
          ├── AdbDevice
          ├── YadbProvider
          ├── Android ControlDriver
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
engine.runtime -X-> ControlDriverType
engine.application -X-> Android implementations
```

## 7. Kiểm thử và phạm vi bao phủ

- `tests/test_ports.py`: kiểm tra Android implementations thỏa các Port.
- `tests/test_android_adapters.py`: kiểm tra identity giữa implementation mới và compatibility exports.
- `tests/test_runtime_injection.py`: fake-Port construction/action/diagnostics; AST import-boundary kiểm tra cả module lẫn symbol bị cấm.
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
| 6 | Thin CLI | Chưa bắt đầu |
| 7 | Architecture tests | Chưa bắt đầu |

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

- Public Request/Response contracts, schema version và strict JSON validation đã có trong source. Tuy nhiên, Thin CLI cho JSON stdin/stdout cùng exit code chuẩn hóa vẫn chưa được triển khai/nghiệm thu.
- Chưa có adapter ngoài Android.
- Chưa có observability thống nhất xuyên Interface/Application/Core/Adapters.
- Stage 5 đã PASS; Stage 6–7 chưa bắt đầu.

## 10. Stage 4 — Extract Application

### Phạm vi đã triển khai trong source

1. Thêm `engine/application.py` với `ApplicationRuntimePort` và `UiAutoApplication`.
2. Application nhận Runtime qua constructor injection; không tự tạo Android adapter và không import implementation nền tảng.
3. Application điều phối các use case CLI, bao gồm nạp/kiểm tra Flow file và gọi Flow engine.
4. `engine/flow.py` giữ `FlowRuntimeProtocol`, `load_and_validate_flow()` và `run_flow()`; `engine/runtime.py` không còn `run_flow_file()` và không import Flow.
5. CLI tạo Android Runtime qua `create_android_runtime()`, bọc bằng `UiAutoApplication` và ủy quyền use case.
6. Thêm `tests/test_application.py` để kiểm thử Application-owned Flow file loading/execution bằng FakeRuntime.

### Bằng chứng kiểm thử Local do người dùng cung cấp

- `pytest`: 24 passed.
- AST syntax check: 30 Python files passed.
- CLI help: thành công sau khi sửa executable bit của `ui-auto/bin/ui-auto`.
- Lỗi CLI trước sửa là permission/mode (`100644`); sau sửa Git mode là `100755`, nội dung file không đổi.
- Cloud HEAD sau lần đồng bộ source/mode: `d5e9e75c81663cd072e20ed7c47710281c6c071e`.
- Kết quả đồng bộ được người dùng xác nhận: Local HEAD khớp remote và working tree sạch.

Các kết quả kiểm thử trên là bằng chứng Local do người dùng gửi; source Cloud xác nhận cấu trúc và quan hệ phụ thuộc, không thay thế output runtime.

### Ranh giới bảo toàn

- Không chuyển logic Flow engine vào Application; Application điều phối, Flow engine giữ validation và execution.
- Không đưa Android composition vào Application.
- Không thay đổi hành vi CLI ngoài việc ủy quyền use case qua Application.
- Không coi Stage 5–7 hoặc toàn bộ kiến trúc đích đã hoàn thành.

## Stage 5 — Normalize Contracts

### Phạm vi đã triển khai trong source

1. Bổ sung public `Request`, `Response`, `ErrorInfo`, `Evidence` và `ResponseStatus`, dùng `SCHEMA_VERSION = "1.0"`.
2. Chuẩn hóa các trường Request: `schema_version`, `request_id`, `operation`, `target`, `options`.
3. Chuẩn hóa Response gồm `request_id`, `status`, `schema_version`, `data`, `evidence`, `error`, `duration_ms` và `ok`.
4. Giữ quy tắc `ok` chỉ true khi status là `verified`; Response `verified` bắt buộc có Evidence và không được kèm Error.
5. Bổ sung `normalize_action_status()` để chuyển enum trạng thái nội bộ sang public status.
6. Bổ sung strict JSON validation đệ quy cho các payload dict/list: key object phải là chuỗi; số thực phải hữu hạn; từ chối kiểu không biểu diễn được bằng JSON và circular reference; chấp nhận shared reference không tạo chu trình.
7. Chuyển Request/Response round-trip tests sang serialize/deserialize JSON thực tế bằng `json.dumps(..., allow_nan=False)` và `json.loads(...)`.

### Bằng chứng kiểm thử Local do người dùng cung cấp

- `pytest tests/test_contracts.py`: **45 passed**.
- Toàn bộ test suite: **60 passed**.
- Commit đồng bộ Cloud: `d6349a3d5fe01331a27a0eb57f4df2dec2e3837e`.
- Output Git đồng bộ xác nhận Local SHA và `origin/main` cùng bằng commit trên; working tree sạch.
- Cloud source tại commit trên xác nhận thay đổi trong `engine/contracts.py` và `tests/test_contracts.py` khớp với phạm vi Stage 5.

Các kết quả kiểm thử là bằng chứng Local do người dùng gửi. Source Cloud xác nhận nội dung triển khai, không thay thế bằng chứng runtime.

### Ranh giới bảo toàn

- Không thay đổi ngữ nghĩa `verified` và `ok`.
- Không trộn trạng thái nội bộ `ActionStatus` với public `ResponseStatus`.
- Không coi việc hoàn thiện Contracts là hoàn thiện Thin CLI.
- JSON stdin/stdout, stdout/stderr separation và exit code chuẩn hóa vẫn thuộc Stage 6.

## 11. Nguyên tắc bằng chứng

Cloud source xác nhận nội dung và quan hệ phụ thuộc đã có trong repository. Output Termux do người dùng gửi xác nhận môi trường, thao tác và kết quả kiểm thử Local.

Khi hai nguồn mâu thuẫn, ghi nhận riêng và xác minh tại đúng điểm mâu thuẫn; không dùng một nguồn thay thế nguồn còn lại.
