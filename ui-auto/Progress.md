# Progress.md — Bản đồ triển khai kiến trúc `ui-auto`

## 1. Cấu trúc source

```text
ui-auto/
├── bin/
│   └── ui-auto
├── engine/
│   ├── __init__.py
│   ├── actions.py
│   ├── contracts.py
│   ├── control_drivers.py
│   ├── device.py
│   ├── flow.py
│   ├── fusion.py
│   ├── navigation.py
│   ├── observation.py
│   ├── perception.py
│   ├── reasoning.py
│   ├── runtime.py
│   ├── verification.py
│   └── yadb.py
└── tests/
    ├── test_contracts.py
    ├── test_flow.py
    ├── test_fusion_navigation.py
    └── test_pipeline.py
```

## 2. Điểm vào và giao diện bên ngoài

### `bin/ui-auto`

Điểm vào CLI của hệ thống. Module này xây dựng parser cho các nhóm yêu cầu, khởi tạo `UiAutoRuntime`, chuyển tham số thành lời gọi runtime và xuất kết quả JSON.

Các nhóm giao diện CLI tương ứng với kiểm tra môi trường, scan, find, tap, nhập văn bản, long-press, swipe, keyevent, wait và run Flow.

Quan hệ chính:

`bin/ui-auto` → `engine.contracts`, `engine.flow`, `engine.reasoning`, `engine.runtime`.

## 3. Bản đồ module engine

### 3.1. Hợp đồng và mô hình dữ liệu

**`engine/contracts.py`**

Định nghĩa enum, dataclass và cấu trúc dữ liệu liên module. Đây là lớp nền cho kết quả lệnh, trạng thái hành động, hình học UI, Snapshot, Node, nguồn gốc dữ liệu và ứng viên mục tiêu.

**`engine/__init__.py`**

Tập hợp và công bố các kiểu dữ liệu hợp đồng chính của package engine.

### 3.2. Giao tiếp thiết bị

**`engine/device.py`**

Adapter giao tiếp ADB. Quản lý gọi tiến trình ADB, shell, pull, danh sách serial online và phân giải endpoint thiết bị.

Phụ thuộc trực tiếp vào `contracts.py`.

**`engine/yadb.py`**

Adapter YADB trên nền `AdbDevice`. Xử lý preflight, dump layout, screenshot, nhập văn bản, xóa văn bản và dữ liệu tạm phía thiết bị.

Phụ thuộc trực tiếp vào `device.py` và `contracts.py`.

### 3.3. Quan sát giao diện

**`engine/observation.py`**

Quản lý vòng đời Snapshot. Điều phối YADB để thu thập XML và ảnh, gắn metadata cho phiên quan sát và biểu diễn trạng thái các nhánh dữ liệu.

Phụ thuộc vào `yadb.py` và `contracts.py`.

**`engine/perception.py`**

Chuyển dữ liệu Snapshot thành Node. Bao gồm parser XML, OCR và template matching trên ảnh màn hình.

Phụ thuộc vào `contracts.py`; sử dụng các thư viện xử lý XML, ảnh và OCR.

**`engine/fusion.py`**

Hợp nhất và loại trùng Node giữa các nguồn nhận thức. Sử dụng Bounds và Provenance để kết hợp dữ liệu hình học, văn bản và thuộc tính nguồn.

Phụ thuộc vào `contracts.py`.

### 3.4. Suy luận và định vị mục tiêu

**`engine/reasoning.py`**

Định nghĩa Selector, SelectionResult, chuẩn hóa văn bản, đánh giá độ mới của Snapshot và lựa chọn TargetCandidate.

Phụ thuộc vào `contracts.py`.

**`engine/navigation.py`**

Xác định vùng cuộn phù hợp, tính toán thao tác vuốt và tìm mục tiêu qua nhiều trạng thái quan sát liên tiếp.

Navigation kết hợp ActionEngine, ObservationManager và Reasoning.

Phụ thuộc vào `actions.py`, `contracts.py`, `observation.py` và `reasoning.py`.

### 3.5. Điều khiển và hành động

**`engine/control_drivers.py`**

Định nghĩa giao diện ControlDriver và hai adapter ADB/UI2. Các adapter biểu diễn thao tác tọa độ và phím trên thiết bị.

Phụ thuộc vào `contracts.py` và `device.py`.

**`engine/actions.py`**

ActionEngine kết hợp YadbProvider với ControlDriver. Module này chuyển các yêu cầu tương tác thành lời gọi adapter và biểu diễn kết quả thực thi thành ActionResult.

Phụ thuộc vào `contracts.py`, `control_drivers.py` và `yadb.py`.

### 3.6. Xác minh

**`engine/verification.py`**

Chứa logic so sánh Snapshot, xác minh trạng thái Selector và chờ điều kiện giao diện. Module này chuyển kết quả hành động chưa xác minh thành kết quả có bằng chứng hậu điều kiện.

Phụ thuộc vào `contracts.py`, `observation.py` và `reasoning.py`.

### 3.7. Điều phối và tự động hóa

**`engine/runtime.py`**

UiAutoRuntime là điểm kết nối các module. Runtime tạo adapter thiết bị, ObservationManager, ActionEngine và driver; sau đó điều phối nhận thức, hợp nhất, lựa chọn mục tiêu, navigation, verification và Flow.

Đây là module có quan hệ phụ thuộc rộng nhất trong engine.

**`engine/flow.py`**

Flow Engine đọc và xác thực cấu trúc kịch bản JSON, biểu diễn selector cho từng bước, điều phối thực thi, điều kiện trước/sau và retry có giới hạn.

Flow phụ thuộc vào `contracts.py` và `reasoning.py`; nó gọi các năng lực runtime thông qua giao diện `FlowRuntimeProtocol`.

## 4. Đồ thị phụ thuộc giữa các lớp

```text
bin/ui-auto
    ├── contracts
    ├── reasoning
    ├── flow
    └── runtime
          ├── device
          ├── yadb
          │     └── device
          ├── observation
          │     └── yadb
          ├── perception
          ├── fusion
          ├── reasoning
          ├── control_drivers
          │     └── device
          ├── actions
          │     ├── yadb
          │     └── control_drivers
          ├── navigation
          │     ├── observation
          │     ├── reasoning
          │     └── actions
          ├── verification
          │     ├── observation
          │     └── reasoning
          └── flow
```

`contracts.py` là lớp dữ liệu dùng chung. `device.py` là nền giao tiếp thiết bị. Các module phía trên kết hợp các adapter này thành pipeline nhận thức và điều khiển.

## 5. Các luồng gọi xuyên module

### 5.1. Quan sát và nhận thức

`UiAutoRuntime.scan()` → `ObservationManager.capture()` → `YadbProvider` → `AdbDevice` → `Snapshot` → `perceive_snapshot()` → `parse_yadb_xml()` và các bộ xử lý ảnh tùy chọn → `fuse_nodes()`.

### 5.2. Tìm kiếm và định vị mục tiêu

`UiAutoRuntime.find()` → Snapshot → `_perceive()` → Selector → `select_target()`.

Khi có yêu cầu tìm kiếm qua vùng cuộn, Runtime sử dụng `find_with_scroll()` trong `navigation.py`. Navigation kết hợp lựa chọn vùng cuộn, phát swipe qua ActionEngine và thu thập Snapshot tiếp theo.

### 5.3. Thực thi hành động có hậu kiểm

`UiAutoRuntime` → Snapshot trước thao tác → ActionEngine → YADB hoặc ControlDriver → Snapshot sau thao tác → `verification.py` → ActionResult.

Với thao tác chọn theo Selector, Runtime kết hợp kết quả Reasoning với tọa độ của Node được chọn trước khi phát thao tác điều khiển.

### 5.4. Flow nhiều bước

`run_flow_file()` → `load_and_validate_flow()` → `validate_flow_schema()` → `run_flow()` → `_dispatch_single_step()` → các phương thức của UiAutoRuntime.

Flow giữ kết quả và số lần thử của từng bước, đồng thời sử dụng điều kiện trước/sau để đánh giá trạng thái của chuỗi xử lý.

## 6. Bản đồ kiểm thử theo miền kiến trúc

### `tests/test_contracts.py`

Kiểm tra hợp đồng dữ liệu, trạng thái ActionResult, Bounds, phạm vi chức năng YADB và cơ chế phân giải endpoint ADB.

### `tests/test_pipeline.py`

Kiểm tra parser XML, xử lý mục tiêu mơ hồ, định tuyến driver và ranh giới giữa thực thi với xác minh.

### `tests/test_fusion_navigation.py`

Kiểm tra hợp nhất XML/OCR, bảo toàn thuộc tính nguồn, lựa chọn vùng cuộn và phát hiện điểm kết thúc danh sách.

### `tests/test_flow.py`

Kiểm tra hậu điều kiện selector, wait, xác thực schema Flow và retry có giới hạn.

Bốn nhóm test tương ứng với các miền hợp đồng, pipeline nhận thức/điều khiển, navigation và tự động hóa nhiều bước.

## 7. Mô hình trách nhiệm tổng hợp

| Miền | Module trung tâm | Dữ liệu vào | Kết quả |
|---|---|---|---|
| Thiết bị | `device.py` | Lệnh và thông tin endpoint | CommandResult |
| Thu thập | `yadb.py`, `observation.py` | Thiết bị | Snapshot |
| Nhận thức | `perception.py` | Snapshot | Node |
| Hợp nhất | `fusion.py` | Node từ nhiều nguồn | Node hợp nhất |
| Suy luận | `reasoning.py` | Node, Selector | SelectionResult |
| Điều hướng | `navigation.py` | Node, Selector | Kết quả tìm kiếm qua cuộn |
| Phát hành động | `actions.py`, `control_drivers.py` | Mục tiêu và tham số tương tác | ActionResult chưa xác minh |
| Xác minh | `verification.py` | ActionResult, Snapshot, Selector | ActionResult có hậu kiểm |
| Điều phối | `runtime.py` | Yêu cầu cấp cao | Kết quả tác vụ |
| Tự động hóa | `flow.py` | Flow JSON | Kết quả chuỗi bước |
| Giao diện | `bin/ui-auto` | Tham số CLI | JSON output |
