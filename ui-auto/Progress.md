# Progress.md — Bản đồ triển khai và khoảng cách kiến trúc `ui-auto`

## 1. Mốc xác minh

- Repository: `yosecam80-del/teen-repo-1`
- Branch: `main`
- Cloud HEAD tại lần đồng bộ hồ sơ: `c6985c52db39491577a941787fb409aae701478d`
- Commit cha của lần đồng bộ hồ sơ: `72bfa6bedef31d51e9a819e5c9fbf95d99203e92`
- Stage 1 — Extract Ports: PASS; Local pytest ghi nhận 20 passed.
- Stage 2 — Extract Android Adapters: PASS; Local pytest ghi nhận 21 passed.
- Stage 2 đã được push; SHA trên `origin/main` được người dùng xác nhận trùng Cloud HEAD.
- `Anchor.md` và `Progress.md` đã được cập nhật tại Local, sau đó push cùng commit `c6985c52db39491577a941787fb409aae701478d`; Cloud API xác nhận `main` tại commit này.
- Cloud xác nhận source/commit; output Termux do người dùng cung cấp mới xác nhận kết quả thực thi Local.

## 2. Cấu trúc source hiện tại đã xác minh

```text
ui-auto/
├── bin/
│   └── ui-auto
├── engine/
│   ├── __init__.py
│   ├── actions.py
│   ├── adapters/
│   │   ├── __init__.py
│   │   └── android/
│   │       ├── __init__.py
│   │       ├── control.py
│   │       ├── device.py
│   │       └── yadb.py
│   ├── contracts.py
│   ├── control_drivers.py
│   ├── device.py
│   ├── flow.py
│   ├── fusion.py
│   ├── navigation.py
│   ├── observation.py
│   ├── perception.py
│   ├── ports.py
│   ├── reasoning.py
│   ├── runtime.py
│   ├── verification.py
│   └── yadb.py
└── tests/
    ├── test_android_adapters.py
    ├── test_contracts.py
    ├── test_flow.py
    ├── test_fusion_navigation.py
    ├── test_pipeline.py
    └── test_ports.py
```

## 3. Contracts và Ports

### `engine/contracts.py`

Định nghĩa dữ liệu nội bộ dùng chung như `CommandResult`, `Snapshot`, `Node`, `ActionResult`, enum trạng thái và provenance. Đây chưa phải bộ Request/Response máy-máy hoàn chỉnh theo kiến trúc đích.

### `engine/ports.py`

Định nghĩa bốn Protocol:

- `DevicePort`: `resolve_serial`, `shell`, `pull`.
- `ObservationPort`: resolve serial, dump layout, capture screenshot, cleanup remote prefix.
- `TextInputPort`: input text, clear text.
- `ControlPort`: name, tap, long press, swipe, keyevent.

Các Port biểu diễn capability trung lập; không chứa implementation Android.

## 4. Android adapters và compatibility

### `engine/adapters/android/device.py`

Chứa implementation `AdbDevice`, `DeviceError`, phân giải serial/endpoint và giao tiếp ADB. Dùng `CommandResult`.

### `engine/adapters/android/yadb.py`

Chứa implementation `YadbProvider`, `YadbError`, thao tác YADB cho layout, screenshot, text input và cleanup. Nhận `DevicePort`; cung cấp capability quan sát và nhập liệu.

### `engine/adapters/android/control.py`

Chứa `ControlDriver`, `AdbControlDriver`, `Ui2ControlDriver` và factory `create_control_driver`. Các driver nhận `DevicePort` và cung cấp `ControlPort`.

### Compatibility modules

- `engine/device.py` re-export từ `engine.adapters.android.device`.
- `engine/yadb.py` re-export từ `engine.adapters.android.yadb`.
- `engine/control_drivers.py` re-export từ `engine.adapters.android.control`.

Các wrapper giữ đường import cũ cho CLI/test hiện tại. Chúng không còn là nơi chứa implementation Android.

## 5. Core hiện tại và quan hệ phụ thuộc

### `engine/actions.py`

`ActionEngine` nhận `TextInputPort` và `ControlPort`; không import Android implementation. Dispatch và kết quả vẫn phân biệt `EXECUTED_UNVERIFIED` với xác minh.

### `engine/observation.py`

`ObservationManager` nhận `ObservationPort`; không import YADB implementation. Module quản lý vòng đời Snapshot và dữ liệu tạm.

### `engine/perception.py`, `fusion.py`, `reasoning.py`

Xử lý Snapshot thành Node, hợp nhất Node và lựa chọn mục tiêu. Đây là logic xử lý dữ liệu, không phải Android adapter.

### `engine/navigation.py`

Kết hợp ObservationManager, ActionEngine và Reasoning để tìm mục tiêu qua cuộn. Không trực tiếp gọi ADB/YADB/UI2.

### `engine/verification.py`

So sánh Snapshot, đánh giá Selector và chờ điều kiện. Dùng ObservationManager, Contracts và Reasoning; không tự phát lệnh Android.

### `engine/flow.py`

Kiểm tra Flow JSON và điều phối qua `FlowRuntimeProtocol`. Chưa phải Application Layer độc lập.

### `engine/runtime.py` — nút thắt hiện tại

Runtime vẫn import trực tiếp:

- `engine.control_drivers.create_control_driver`
- `engine.device.AdbDevice`, `DeviceError`
- `engine.yadb.YadbProvider`

Constructor tự tạo Device, YADB, control driver, ObservationManager và ActionEngine.

`doctor()` còn tự kiểm tra `uiautomator2`, resolve serial qua Device, gọi YADB preflight và đánh giá loại control driver. Như vậy Runtime vẫn biết chi tiết Android dù Actions và Observation đã được tách qua Ports.

Runtime cũng dùng `self.control_driver.name` ở các nhánh kết quả hành động. Các tham chiếu này cần chuyển sang capability trung lập được tiêm vào.

### `bin/ui-auto`

CLI hiện import `UiAutoRuntime` và gọi `UiAutoRuntime(serial=args.serial, driver=args.driver)`. Đây là điểm cần chuyển sang gọi Android composition factory ở Stage 3 để Runtime không phải tự tạo adapter.

## 6. Đồ thị phụ thuộc hiện tại

```text
bin/ui-auto
    └── engine.runtime.UiAutoRuntime
          ├── engine.device (compatibility) ──> adapters.android.device
          ├── engine.yadb (compatibility) ────> adapters.android.yadb
          ├── engine.control_drivers (compatibility) -> adapters.android.control
          ├── ObservationManager
          ├── ActionEngine
          ├── Navigation / Perception / Fusion / Reasoning
          ├── Verification
          └── Flow

engine.actions
    ├── TextInputPort
    └── ControlPort

engine.observation
    └── ObservationPort

engine.adapters.android
    ├── device: DevicePort implementation
    ├── yadb: ObservationPort + TextInputPort implementation
    └── control: ControlPort implementation
```

Đồ thị mục tiêu Stage 3:

```text
bin/ui-auto
    └── Android composition factory
          ├── AdbDevice
          ├── YadbProvider
          ├── Android ControlDriver
          └── UiAutoRuntime(Ports + diagnostics capability)
                 ├── ObservationManager
                 ├── ActionEngine
                 └── Core pipeline

engine.runtime
    ├── Contracts
    ├── Ports
    └── Core modules

engine.runtime -X-> Android implementations
```

Đồ thị mục tiêu chưa phải hiện trạng; chỉ được cập nhật thành hiện trạng sau khi Stage 3 có source và test xác nhận.

## 7. Kiểm thử đã có

- `tests/test_ports.py`: kiểm tra Android implementations thỏa các Port.
- `tests/test_android_adapters.py`: kiểm tra identity giữa implementation mới và compatibility exports.
- `tests/test_contracts.py`, `test_pipeline.py`, `test_fusion_navigation.py`, `test_flow.py`: regression cho Contracts, pipeline, fusion/navigation và Flow.
- Local output sau Stage 2: `21 passed in 0.46s`.
- Chưa có test chứng minh Runtime được khởi tạo bằng fake Ports mà không import hoặc khởi tạo Android implementation.

## 8. Trạng thái các Stage

| Stage | Phạm vi | Trạng thái |
|---|---|---|
| 1 | Extract Ports | PASS |
| 2 | Extract Android Adapters + compatibility wrappers | PASS |
| 3 | Decouple Core from Android | Đã duyệt, chưa thực thi |
| 4 | Extract Application | Chưa bắt đầu |
| 5 | Normalize Contracts | Chưa bắt đầu |
| 6 | Thin CLI | Chưa bắt đầu |
| 7 | Architecture tests | Chưa bắt đầu |

## 9. Kế hoạch Stage 3 đã duyệt

### Mục tiêu

Đảo chiều phụ thuộc tại composition boundary. Runtime/pipeline nhận capability trung lập, không tự tạo hoặc import Android implementation.

### Phạm vi dự kiến

1. Thiết kế constructor injection cho `UiAutoRuntime`, nhận `ObservationPort`, `TextInputPort`, `ControlPort` và capability chẩn đoán nền tảng được tiêm vào.
2. Runtime tiếp tục tạo các đối tượng Core `ObservationManager` và `ActionEngine` từ các Port; không tự tạo Device/YADB/Control implementation.
3. Tạo Android composition factory trong adapter boundary. Factory chịu trách nhiệm tạo `AdbDevice`, `YadbProvider`, control driver và callback/chẩn đoán Android.
4. Chuyển `doctor()` đặc thù Android ra composition/adapter layer; Runtime chỉ gọi capability chẩn đoán đã tiêm, không import `DeviceError`, `ControlDriverType`, `uiautomator2` hoặc module Android.
5. Chuyển CLI sang khởi tạo Runtime qua Android composition factory, giữ nguyên tham số `--serial`, `--driver` và hành vi lệnh hiện tại.
6. Giữ compatibility exports cho các import cũ trong giai đoạn chuyển tiếp.
7. Bổ sung fake-Port tests để chứng minh Runtime khởi tạo được mà không cần Android implementation; bổ sung kiểm tra ranh giới import để ngăn Runtime phụ thuộc Android trở lại.
8. Chạy toàn bộ regression tests; không mở rộng sang tách Application của Stage 4.

### Ranh giới phải bảo toàn

- Không chuyển logic nghiệp vụ Core sang Android adapter.
- Adapter chỉ cung cấp capability nền tảng và chẩn đoán nền tảng.
- Không thêm Port chỉ để né import; mỗi Port phải biểu diễn capability thực sự cần.
- Không thay đổi ngữ nghĩa Flow, ActionResult, Verification hoặc hành vi CLI ngoài phần bắt buộc.
- Không xóa compatibility wrappers trong Stage 3.
- Không thay đổi Contracts máy-máy hoặc triển khai Application Layer trong Stage 3.

## 10. Giới hạn và UNKNOWN

- Local source sau Stage 2 được báo cáo đã push; chưa có output Local mới sau thao tác cập nhật hai sổ.
- Chưa kiểm chứng Runtime có thể khởi tạo hoàn toàn bằng fake Ports.
- Chưa có Application Layer độc lập.
- Chưa có Request/Response JSON stdin/stdout hoàn chỉnh, schema version và exit code chuẩn hóa.
- Chưa có adapter ngoài Android.
- Chưa có observability thống nhất xuyên Interface/Application/Core/Adapters.

## 11. Nguyên tắc bằng chứng

Cloud source/commit xác nhận nội dung và quan hệ phụ thuộc đã push. Output Termux do người dùng gửi xác nhận môi trường, thao tác và kết quả kiểm thử Local. Khi hai nguồn mâu thuẫn, ghi nhận riêng và xác minh tại đúng điểm mâu thuẫn; không dùng một nguồn thay thế nguồn còn lại.
