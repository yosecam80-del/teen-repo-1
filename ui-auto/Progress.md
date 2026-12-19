# Progress.md — Bản đồ triển khai và khoảng cách kiến trúc `ui-auto`

## 1. Phạm vi tài liệu

Tài liệu này mô tả hai lớp thông tin riêng biệt:

- **Hiện trạng đã xác minh:** source đang tồn tại, trách nhiệm module và quan hệ phụ thuộc hiện tại.
- **Ánh xạ kiến trúc đích:** miền trách nhiệm mà các module hiện tại sẽ đảm nhiệm hoặc cần được tách ra.

Cấu trúc kiến trúc đích không được hiểu là cấu trúc source đã triển khai. Những nền tảng chưa có adapter không được mô tả là đã hỗ trợ.

## 2. Cấu trúc source hiện tại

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

## 3. Điểm vào và giao diện hiện tại

### `bin/ui-auto`

Điểm vào CLI hiện tại. Module xây dựng parser, khởi tạo `UiAutoRuntime`, chuyển tham số thành lời gọi Runtime và xuất kết quả JSON.

Các nhóm giao diện hiện có gồm kiểm tra môi trường, scan, find, tap, nhập văn bản, long-press, swipe, keyevent, wait và run Flow.

Quan hệ chính:

`bin/ui-auto` → `engine.contracts`, `engine.flow`, `engine.reasoning`, `engine.runtime`.

CLI hiện tại đã có JSON output nhưng chưa đồng nghĩa toàn bộ hợp đồng Request/Response máy-máy mới đã được chuẩn hóa. Các yêu cầu JSON stdin, schema version thống nhất, stdout/stderr tách biệt và exit code theo trạng thái là mục tiêu kiến trúc cần triển khai.

## 4. Bản đồ module hiện tại

### 4.1. Hợp đồng và dữ liệu

**`engine/contracts.py`**

Định nghĩa enum, dataclass và cấu trúc dữ liệu dùng chung giữa các module. Bao gồm CommandResult, Bounds, Node, TargetCandidate, Snapshot, ActionResult, ActionStatus, BranchStatus và Provenance.

Đây là nền dữ liệu hiện tại, nhưng chưa phải toàn bộ hợp đồng giao tiếp bên ngoài theo kiến trúc mới. Request, Response, schema version, Error và Evidence cần được chuẩn hóa ở cấp giao tiếp máy-máy.

**`engine/__init__.py`**

Công bố các kiểu dữ liệu hợp đồng chính của package engine.

### 4.2. Giao tiếp và adapter Android hiện tại

**`engine/device.py`**

Adapter ADB. Quản lý gọi tiến trình ADB, shell, pull, danh sách serial online và phân giải endpoint thiết bị.

Phụ thuộc vào `contracts.py`.

**`engine/yadb.py`**

Adapter YADB trên nền `AdbDevice`. Xử lý preflight, dump layout, screenshot, nhập văn bản, xóa văn bản và dữ liệu tạm phía thiết bị.

Phụ thuộc vào `device.py` và `contracts.py`.

**`engine/control_drivers.py`**

Định nghĩa `ControlDriver` và hai triển khai ADB/UI2. Các driver biểu diễn thao tác tọa độ và phím trên Android.

Phụ thuộc vào `contracts.py` và `device.py`.

Ba module này chứa chi tiết nền tảng Android. Trong kiến trúc đích, chúng thuộc miền Android Adapters và không được Core phụ thuộc trực tiếp.

### 4.3. Quan sát

**`engine/observation.py`**

Quản lý vòng đời Snapshot. Điều phối YADB để thu thập XML và ảnh, gắn metadata cho phiên quan sát và biểu diễn trạng thái các nhánh dữ liệu.

Phụ thuộc vào `yadb.py` và `contracts.py`.

Trong kiến trúc đích, logic vòng đời quan sát thuộc Core Observation; việc thu thập dữ liệu Android phải được thực hiện qua Observation Port và Android adapter.

### 4.4. Nhận thức và hợp nhất

**`engine/perception.py`**

Chuyển dữ liệu Snapshot thành Node. Bao gồm parser XML, OCR và template matching trên ảnh màn hình.

Phụ thuộc vào `contracts.py`; sử dụng các thư viện xử lý XML, ảnh và OCR.

**`engine/fusion.py`**

Hợp nhất và loại trùng Node giữa các nguồn nhận thức. Sử dụng Bounds và Provenance để kết hợp dữ liệu hình học, văn bản và thuộc tính nguồn.

Phụ thuộc vào `contracts.py`.

Hai module thuộc miền Core Perception trong kiến trúc đích. Fusion là bước xử lý dữ liệu nhận thức, không phải adapter nền tảng.

### 4.5. Suy luận và định vị

**`engine/reasoning.py`**

Định nghĩa Selector, SelectionResult, chuẩn hóa văn bản, đánh giá độ mới của Snapshot và lựa chọn TargetCandidate.

Phụ thuộc vào `contracts.py`.

Module thuộc Core Reasoning trong kiến trúc đích.

**`engine/navigation.py`**

Xác định vùng cuộn phù hợp, tính toán thao tác vuốt và tìm mục tiêu qua nhiều trạng thái quan sát liên tiếp.

Navigation kết hợp ActionEngine, ObservationManager và Reasoning; phụ thuộc vào `actions.py`, `contracts.py`, `observation.py` và `reasoning.py`.

Trong kiến trúc đích, Navigation là năng lực Core cấp cao. Phụ thuộc trực tiếp hiện tại vào ActionEngine và ObservationManager cần được đánh giá để chuyển sang Ports hoặc giao diện năng lực ổn định.

### 4.6. Hành động

**`engine/actions.py`**

`ActionEngine` kết hợp `YadbProvider` với `ControlDriver`. Module chuyển yêu cầu tương tác thành lời gọi adapter và biểu diễn kết quả thực thi thành ActionResult.

Phụ thuộc vào `contracts.py`, `control_drivers.py` và `yadb.py`.

Đây là điểm ghép hiện tại giữa logic hành động và công cụ Android. Kiến trúc đích cần tách logic Actions trong Core khỏi các chi tiết điều khiển và nhập liệu Android thông qua Ports.

### 4.7. Xác minh

**`engine/verification.py`**

Chứa logic so sánh Snapshot, xác minh trạng thái Selector và chờ điều kiện giao diện. Module sử dụng `contracts.py`, `observation.py` và `reasoning.py`.

Trong kiến trúc đích, Verification thuộc Core và phải tạo Evidence có cấu trúc. Adapter chỉ cung cấp dữ liệu quan sát/thực thi; không tự cấp kết luận nghiệp vụ `verified`.

Cần giữ phân biệt giữa thay đổi Snapshot và đạt hậu điều kiện ngữ nghĩa. Một Snapshot thay đổi không tự chứng minh mục tiêu mong muốn đã xảy ra.

### 4.8. Điều phối và Workflow

**`engine/runtime.py`**

`UiAutoRuntime` hiện là điểm kết nối trung tâm. Runtime tạo adapter thiết bị, ObservationManager, ActionEngine và driver; đồng thời điều phối Perception, Fusion, Reasoning, Navigation, Verification và Flow.

Đây là module có quan hệ phụ thuộc rộng nhất trong engine. Nó đang gộp nhiều trách nhiệm thuộc Application, Core và khởi tạo Adapters.

Trong kiến trúc đích, trách nhiệm này phải được phân rã: Application điều phối vòng đời tác vụ; Core cung cấp năng lực tự động hóa; Adapter được khởi tạo và cung cấp qua composition boundary.

**`engine/flow.py`**

Flow Engine đọc và xác thực cấu trúc kịch bản JSON, biểu diễn selector cho từng bước, điều phối thực thi, điều kiện trước/sau và retry có giới hạn.

Flow phụ thuộc vào `contracts.py` và `reasoning.py`; gọi năng lực Runtime thông qua `FlowRuntimeProtocol`.

Trong kiến trúc đích, Workflow là mô hình tác vụ nhiều bước thuộc Core/Application theo ranh giới cần được làm rõ. Việc gọi Runtime cụ thể hiện tại cần được thay bằng hợp đồng năng lực ổn định, không phụ thuộc vào một lớp điều phối nguyên khối.

## 5. Đồ thị phụ thuộc hiện tại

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

`contracts.py` là lớp dữ liệu dùng chung. `device.py` là nền giao tiếp ADB. Các module phía trên kết hợp adapter và logic nhận thức/điều khiển thành pipeline hiện tại.

Đồ thị này mô tả hiện trạng source đã được lập bản đồ; không phải đồ thị phụ thuộc mục tiêu sau tái cấu trúc.

## 6. Các luồng gọi hiện tại

### 6.1. Quan sát và nhận thức

`UiAutoRuntime.scan()` → `ObservationManager.capture()` → `YadbProvider` → `AdbDevice` → `Snapshot` → `perceive_snapshot()` → `parse_yadb_xml()` và các bộ xử lý ảnh tùy chọn → `fuse_nodes()`.

### 6.2. Tìm kiếm mục tiêu

`UiAutoRuntime.find()` → Snapshot → `_perceive()` → Selector → `select_target()`.

Khi tìm qua vùng cuộn, Runtime sử dụng `find_with_scroll()` trong `navigation.py`. Navigation kết hợp chọn vùng cuộn, phát swipe qua ActionEngine và thu thập Snapshot tiếp theo.

### 6.3. Thực thi và hậu kiểm

`UiAutoRuntime` → Snapshot trước thao tác → ActionEngine → YADB hoặc ControlDriver → Snapshot sau thao tác → Verification → ActionResult.

Với thao tác chọn theo Selector, Runtime kết hợp kết quả Reasoning với tọa độ Node được chọn trước khi phát thao tác điều khiển.

### 6.4. Flow nhiều bước

`run_flow_file()` → `load_and_validate_flow()` → `validate_flow_schema()` → `run_flow()` → `_dispatch_single_step()` → các phương thức của UiAutoRuntime.

Flow giữ kết quả và số lần thử của từng bước, đồng thời sử dụng điều kiện trước/sau để đánh giá chuỗi xử lý.

## 7. Bản đồ kiểm thử hiện tại

**`tests/test_contracts.py`**

Kiểm tra hợp đồng dữ liệu, trạng thái ActionResult, Bounds, phạm vi chức năng YADB và cơ chế phân giải endpoint ADB.

**`tests/test_pipeline.py`**

Kiểm tra parser XML, xử lý mục tiêu mơ hồ, định tuyến driver và ranh giới giữa thực thi với xác minh.

**`tests/test_fusion_navigation.py`**

Kiểm tra hợp nhất XML/OCR, bảo toàn thuộc tính nguồn, lựa chọn vùng cuộn và phát hiện điểm kết thúc danh sách.

**`tests/test_flow.py`**

Kiểm tra hậu điều kiện selector, wait, xác thực schema Flow và retry có giới hạn.

Các nhóm test hiện tại chưa đại diện đầy đủ cho hợp đồng CLI máy-máy mới, Ports/Adapters độc lập hoặc khả năng kiểm thử Core không cần thiết bị thật.

## 8. Ánh xạ source hiện tại sang kiến trúc đích

| Source hiện tại | Miền kiến trúc đích | Nhận định |
|---|---|---|
| `bin/ui-auto` | Interface | Cần tách parser, input và output |
| `engine/contracts.py` | Contracts | Cần mở rộng hợp đồng Request/Response/Error/Evidence |
| `engine/device.py` | Android Adapter / Device | Chứa giao tiếp ADB |
| `engine/yadb.py` | Android Adapter / Observation + Text Input | Chứa giao tiếp YADB |
| `engine/control_drivers.py` | Android Adapter / Control | Chứa driver ADB/UI2 |
| `engine/observation.py` | Core Observation + Port boundary | Cần tách logic quan sát khỏi YADB |
| `engine/perception.py` | Core Perception | Logic nhận thức |
| `engine/fusion.py` | Core Perception | Hợp nhất dữ liệu nhận thức |
| `engine/reasoning.py` | Core Reasoning | Logic lựa chọn mục tiêu |
| `engine/actions.py` | Core Actions + Port boundary | Đang ghép Core với adapter |
| `engine/verification.py` | Core Verification | Cần chuẩn hóa Evidence |
| `engine/navigation.py` | Core Navigation | Cần giảm phụ thuộc trực tiếp vào module thực thi |
| `engine/flow.py` | Core Workflow / Application boundary | Cần làm rõ hợp đồng điều phối |
| `engine/runtime.py` | Application + Composition boundary | Cần phân rã trách nhiệm |

## 9. Khoảng cách kiến trúc đã xác định

### 9.1. Giao tiếp máy-máy

CLI hiện có JSON output nhưng cần hợp đồng Request/Response thống nhất, JSON stdin, schema version, lỗi có cấu trúc, stdout/stderr tách biệt và mã thoát ổn định.

### 9.2. Ranh giới Application/Core

`UiAutoRuntime` hiện kết nối nhiều miền và khởi tạo adapter. Cần tách điều phối tác vụ khỏi logic tự động hóa và composition của adapter.

### 9.3. Ranh giới Ports/Adapters

ADB, YADB và UI2 hiện được nối trực tiếp vào engine qua các module hiện tại. Cần xác định Ports trung lập và đưa chi tiết Android ra ngoài Core.

### 9.4. Contracts và Evidence

`contracts.py` đã có các kiểu dữ liệu nội bộ như Snapshot, Node, ActionResult và Provenance. Cần bổ sung/chuẩn hóa hợp đồng bên ngoài và bằng chứng xác minh có cấu trúc, không làm lẫn mô hình nội bộ với giao thức CLI.

### 9.5. Workflow và an toàn retry

Flow đã có điều kiện, timeout và retry giới hạn. Kiến trúc mới cần làm rõ tính lặp an toàn theo loại hành động, tránh retry mù thao tác có tác dụng phụ và thống nhất trạng thái từng bước.

### 9.6. Kiểm thử độc lập nền tảng

Các test hiện tại tập trung vào contracts, pipeline Android, fusion/navigation và Flow. Cần bổ sung kiểm thử Core bằng adapter giả lập, kiểm thử hợp đồng và kiểm thử tích hợp riêng cho Android adapter.

### 9.7. Observability

Cần chuẩn hóa request ID, log chẩn đoán, trace các bước và thời lượng. Log phải tách khỏi stdout JSON.

## 10. Quan hệ kiến trúc đích

Đồ thị phụ thuộc mục tiêu:

```text
Consumers
    |
Interface
    |
Application
    |
Core
    |
Ports
    |
Adapters
    |
Platform

Contracts: dùng xuyên Interface, Application, Core và Adapters.
Observability: ghi nhận xuyên suốt các miền mà không thay đổi kết quả.
```

Nguyên tắc phụ thuộc:

- Core phụ thuộc Contracts và Ports, không phụ thuộc Adapters.
- Adapters hiện thực Ports và chuyển đổi dữ liệu theo Contracts.
- Application điều phối Core, không gọi công cụ nền tảng trực tiếp.
- Interface không chứa logic nghiệp vụ.
- Contracts không chứa logic thực thi.
- Observability không làm thay đổi ngữ nghĩa kết quả.

Đây là đồ thị kiến trúc đích, không phải mô tả source hiện tại.

## 11. Ranh giới đã xác minh và giới hạn thông tin

Đã xác định trong source hiện tại:
- CLI Python tại `bin/ui-auto`.
- Engine Android trong `engine/`.
- Adapter ADB, YADB và UI2.
- Pipeline Observation → Perception/Fusion → Reasoning → Actions → Verification.
- Workflow JSON qua `flow.py`.
- Các nhóm kiểm thử trong `tests/`.

Chưa được triển khai hoặc chưa được xác minh trong source hiện tại:
- Hợp đồng JSON stdin/stdout hoàn chỉnh theo schema mới.
- Mã thoát ổn định tương ứng toàn bộ trạng thái chuẩn.
- Application Layer độc lập.
- Core độc lập Android.
- Ports/Adapters hoàn chỉnh.
- Adapter ngoài Android.
- Observability thống nhất xuyên các miền.
- Kiểm thử Core hoàn toàn không cần thiết bị Android.

