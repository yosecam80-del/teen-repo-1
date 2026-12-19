# Progress.md — Bản đồ triển khai và khoảng cách kiến trúc `ui-auto`

## 1. Mốc xác minh

- Repository: `yosecam80-del/teen-repo-1`
- Branch: `main`
- Cloud HEAD hiện tại đã xác minh trên `main`: `73d5f457e8e763ce3837f64db6479dd7e63edc86`.
- Commit triển khai Stage 3: `76345b93e2a5b251ea5a2213a8f0e4da9fbd5724`.
- Commit đồng bộ hồ sơ/source mới nhất lên `origin/main`: `73d5f457e8e763ce3837f64db6479dd7e63edc86`.
- Stage 1 — Extract Ports: PASS; Local pytest trước đây ghi nhận 20 passed.
- Stage 2 — Extract Android Adapters + compatibility wrappers: PASS; Local pytest trước đây ghi nhận 21 passed.
- Stage 3 — Decouple Core from Android: PASS; implementation và import-boundary regression đã được push lên `main`. Local pytest sau lượt siết import-boundary: 23 passed.
- Cloud source/commit xác nhận nội dung đã push; output Termux do người dùng gửi xác nhận thực thi Local.

## 2. Cấu trúc source hiện tại đã xác minh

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
    ├── test_contracts.py
    ├── test_flow.py
    ├── test_fusion_navigation.py
    ├── test_pipeline.py
    ├── test_ports.py
    └── test_runtime_injection.py
```

## 3. Contracts và Ports

### `engine/contracts.py`

Định nghĩa dữ liệu nội bộ dùng chung như `CommandResult`, `Snapshot`, `Node`, `ActionResult`, enum trạng thái và provenance. Đây chưa phải bộ Request/Response máy-máy hoàn chỉnh theo kiến trúc đích.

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

`ActionEngine` nhận `TextInputPort` + `ControlPort`; `ObservationManager` nhận `ObservationPort`. Hai module không tự tạo Android implementation.

### `engine/perception.py`, `fusion.py`, `reasoning.py`, `navigation.py`, `verification.py`

Xử lý Snapshot, Node, lựa chọn mục tiêu, điều hướng và xác minh. Không trực tiếp gọi ADB/YADB/UI2.

### `engine/flow.py`

Kiểm tra Flow JSON và điều phối qua `FlowRuntimeProtocol`. Chưa phải Application Layer độc lập.

### `engine/runtime.py`

- Constructor nhận `ObservationPort`, `TextInputPort`, `ControlPort` và diagnostics callback.
- Runtime tự tạo `ObservationManager` và `ActionEngine` từ capability được inject.
- `doctor()` chỉ gọi diagnostics callback.
- Không tự tạo Device/YADB/control driver.
- Import từ Contracts chỉ còn dữ liệu/trạng thái trung lập; không import `ControlDriverType`.
- Không import Android implementation, compatibility modules hoặc platform selection symbols.

### `bin/ui-auto`

CLI gọi `create_android_runtime(serial=args.serial, driver=args.driver)`. Tham số `--serial`, `--driver` và luồng lệnh hiện hữu được giữ lại.

## 6. Đồ thị phụ thuộc thực tế sau Stage 3

```text
bin/ui-auto
    ├── engine.contracts.ControlDriverType
    └── engine.adapters.android.runtime_factory
          ├── AdbDevice
          ├── YadbProvider
          ├── Android ControlDriver
          └── UiAutoRuntime(Ports + diagnostics callback)

engine.runtime
    ├── Contracts trung lập
    ├── Ports
    ├── ObservationManager
    ├── ActionEngine
    └── Core pipeline

engine.runtime -X-> Android implementations
engine.runtime -X-> compatibility modules
engine.runtime -X-> ControlDriverType
```

## 7. Kiểm thử và bằng chứng

- `tests/test_ports.py`: kiểm tra Android implementations thỏa các Port.
- `tests/test_android_adapters.py`: kiểm tra identity giữa implementation mới và compatibility exports.
- `tests/test_runtime_injection.py`: fake-Port construction/action/diagnostics; AST import-boundary kiểm tra cả module lẫn symbol bị cấm.
- `tests/test_contracts.py`, `test_pipeline.py`, `test_fusion_navigation.py`, `test_flow.py`: regression Contracts, pipeline, fusion/navigation và Flow.
- Stage 3 implementation commit: `76345b93e2a5b251ea5a2213a8f0e4da9fbd5724`.
- Lượt kiểm thử trước khi siết import-boundary: 23 passed.
- Lượt regression sau sửa đổi: `23 passed in 0.37s`, `PYTEST_EXIT=0`; output Termux do người dùng gửi xác nhận Local.
- Commit `73d5f457e8e763ce3837f64db6479dd7e63edc86` có parent là commit triển khai Stage 3 `76345b93e2a5b251ea5a2213a8f0e4da9fbd5724`; Cloud branch `main` đã được xác minh tại SHA mới.

## 8. Trạng thái các Stage

| Stage | Phạm vi | Trạng thái |
|---|---|---|
| 1 | Extract Ports | PASS |
| 2 | Extract Android Adapters + compatibility wrappers | PASS |
| 3 | Decouple Core from Android | PASS |
| 4 | Extract Application | Chưa bắt đầu |
| 5 | Normalize Contracts | Chưa bắt đầu |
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
8. Toàn bộ regression tests được chạy; không mở rộng sang Stage 4.

### Ranh giới bảo toàn

- Không chuyển logic nghiệp vụ Core sang Android adapter.
- Không thêm Port không có capability thực.
- Không thay đổi ngữ nghĩa Flow, ActionResult, Verification hoặc hành vi CLI ngoài phần composition.
- Không xóa compatibility wrappers.
- Không thay đổi Contracts máy-máy hoặc triển khai Application Layer.

## 10. Giới hạn và UNKNOWN

- Chưa có Application Layer độc lập.
- Chưa có Request/Response JSON stdin/stdout hoàn chỉnh, schema version và exit code chuẩn hóa.
- Chưa có adapter ngoài Android.
- Chưa có observability thống nhất xuyên Interface/Application/Core/Adapters.
- Stage 4–7 chưa bắt đầu.

## 11. Nguyên tắc bằng chứng

Cloud source/commit xác nhận nội dung và quan hệ phụ thuộc đã push. Output Termux do người dùng gửi xác nhận môi trường, thao tác và kết quả kiểm thử Local. Khi hai nguồn mâu thuẫn, ghi nhận riêng và xác minh tại đúng điểm mâu thuẫn; không dùng một nguồn thay thế nguồn còn lại.
