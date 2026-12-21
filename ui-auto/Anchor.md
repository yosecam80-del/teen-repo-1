# Anchor.md — Kiến trúc nền `ui-auto`

## 1. Định nghĩa sản phẩm

`ui-auto` (Personal Universal UI Automation Engine) là bộ máy tự động hóa giao diện cá nhân, cung cấp CLI độc lập và thống nhất cho con người lẫn máy móc.

Hệ thống tiếp nhận yêu cầu có cấu trúc, quan sát giao diện, nhận thức thành phần, định vị mục tiêu, thực thi tương tác, điều phối quy trình và xác minh kết quả. Các năng lực cốt lõi được tổ chức độc lập với nền tảng thông qua hợp đồng dữ liệu và adapter.

Thiết kế ưu tiên máy-máy (machine-first), đồng thời duy trì khả năng sử dụng trực tiếp bởi con người. CLI là giao diện điều khiển chính thức; JSON là hợp đồng dữ liệu chuẩn giữa `ui-auto` và các thành phần gọi nó.

Tính phổ quát nằm ở kiến trúc mở rộng qua adapter, không phải tuyên bố hỗ trợ mọi nền tảng ngay từ đầu. Android là nền tảng đầu tiên và là adapter duy nhất đã được triển khai, xác minh trong source hiện tại.

## 2. Mục tiêu và ranh giới hệ thống

`ui-auto` cung cấp một engine tự động hóa giao diện có thể được gọi độc lập từ:

- Người dùng qua CLI.
- Shell script và chương trình bên ngoài.
- AI Agent và các hệ thống điều phối.
- Pipeline tự động hóa nhiều bước.

Hệ thống chịu trách nhiệm về vòng đời tác vụ tự động hóa giao diện: tiếp nhận yêu cầu, kiểm tra hợp lệ, lập kế hoạch, quan sát, suy luận, phát hành động, xác minh và trả kết quả có cấu trúc.

Hệ thống không mặc định là daemon, dịch vụ mạng hay máy chủ điều khiển thường trú. Mô hình vận hành ban đầu là một tiến trình CLI độc lập cho mỗi yêu cầu. Không yêu cầu daemon/server hoặc giao thức mạng riêng trong kiến trúc giai đoạn đầu.

Ranh giới trách nhiệm:

- Interface tiếp nhận và biểu diễn yêu cầu/kết quả.
- Application kiểm tra, lập kế hoạch và điều phối tác vụ.
- Core chứa logic tự động hóa độc lập nền tảng.
- Ports định nghĩa năng lực mà Core cần.
- Adapters hiện thực các năng lực đó trên từng nền tảng.
- Contracts chuẩn hóa dữ liệu, trạng thái, lỗi và bằng chứng.
- Observability ghi nhận log, trace, thời lượng và chẩn đoán.

## 3. Kiến trúc phân lớp

### 3.1. Interface Layer

Cung cấp CLI và các phương thức giao tiếp máy-máy.

Đầu vào:
- Tham số CLI cho các thao tác trực tiếp.
- JSON qua đối số hoặc stdin cho yêu cầu có cấu trúc.

Đầu ra:
- Một JSON object hoàn chỉnh cho một yêu cầu thông thường.
- Mã thoát ổn định để shell và pipeline xử lý.
- JSONL chỉ dành cho trường hợp phát sự kiện liên tục trong tương lai.

Quy tắc luồng dữ liệu:
- stdout chỉ chứa dữ liệu máy đọc được.
- stderr dành cho log, cảnh báo và chẩn đoán.
- Không trộn văn bản log vào JSON kết quả.
- Interface chuyển đổi giao tiếp thành lời gọi Application; không chứa logic tự động hóa giao diện.

### 3.2. Application Layer

Tiếp nhận yêu cầu đã được Interface chuyển đổi, chịu trách nhiệm:

- Kiểm tra cấu trúc và tham số yêu cầu.
- Kiểm tra khả năng đáp ứng của nền tảng/adapter.
- Lập kế hoạch và phân rã tác vụ.
- Điều phối các năng lực Core.
- Quản lý timeout, retry và trạng thái toàn tác vụ.
- Tổng hợp kết quả, lỗi và bằng chứng để trả về Interface.

Application không trực tiếp gọi ADB, YADB hoặc công cụ riêng của nền tảng.

### 3.3. Core Engine

Chứa logic nghiệp vụ tự động hóa giao diện, độc lập với chi tiết triển khai của nền tảng.

Các miền năng lực:

- Observation: thu thập trạng thái giao diện.
- Perception: chuyển dữ liệu quan sát thành biểu diễn có cấu trúc.
- Reasoning: đánh giá selector, ứng viên và mục tiêu.
- Actions: biểu diễn và điều phối hành động tương tác.
- Verification: đánh giá hậu điều kiện và tạo bằng chứng.
- Workflow: mô hình hóa quy trình gồm nhiều bước.

Core chỉ phụ thuộc Contracts và các Ports cần thiết. Core không được import hoặc gọi trực tiếp adapter Android, ADB, YADB hay thư viện đặc thù nền tảng.

### 3.4. Ports & Adapters

Ports là hợp đồng năng lực mà Core cần, ví dụ:

- Device access.
- UI observation.
- UI control.
- Text input.
- Platform capability discovery.

Adapters hiện thực các Ports trên nền tảng cụ thể.

Android là adapter đầu tiên, hiện sử dụng ADB cho giao tiếp thiết bị và điều khiển, YADB cho quan sát giao diện và nhập văn bản. ADB là control backend duy nhất trong adapter Android hiện tại. Adapter nền tảng mới chỉ được bổ sung khi có thiết kế, triển khai và kiểm thử riêng; không được coi là năng lực đã có chỉ vì kiến trúc cho phép mở rộng.

Adapter chịu trách nhiệm chuyển đổi yêu cầu trung lập của Core thành thao tác nền tảng và chuẩn hóa kết quả trả về. Adapter không tự quyết định mục tiêu nghiệp vụ hoặc thay thế logic Reasoning/Verification.

### 3.5. Contracts

Contracts là chuẩn dữ liệu dùng chung giữa Interface, Application, Core và Adapters.

Các nhóm hợp đồng:

- Request: yêu cầu tác vụ.
- Response: kết quả tác vụ.
- Schema version: phiên bản cấu trúc dữ liệu.
- Status: trạng thái xử lý.
- Error: lỗi có cấu trúc.
- Evidence: bằng chứng xác minh.
- Event: sự kiện thực thi khi cần streaming.

Hợp đồng phải ổn định, có phiên bản và không phụ thuộc cách biểu diễn nội bộ của một adapter.

### 3.6. Observability

Ghi nhận dữ liệu phục vụ chẩn đoán và truy vết:

- Log và mức độ nghiêm trọng.
- Request ID và liên kết các bước.
- Thời lượng từng giai đoạn.
- Lỗi Interface, Application, Core và Adapter.
- Bằng chứng quan sát và xác minh.

Observability không được làm thay đổi ngữ nghĩa kết quả tác vụ. Log không được làm bẩn stdout của giao diện máy-máy.

## 4. Hợp đồng giao tiếp máy-máy

JSON là định dạng dữ liệu chuẩn. Mỗi yêu cầu có cấu trúc phải mang định danh và phiên bản schema.

Mô hình Request mục tiêu:

- `schema_version`: phiên bản hợp đồng.
- `request_id`: định danh yêu cầu.
- `operation`: năng lực cần thực hiện.
- `target`: mô tả mục tiêu nếu thao tác cần mục tiêu.
- `options`: timeout, xác minh và tùy chọn thực thi.

Mô hình Response mục tiêu:

- `schema_version`: phiên bản hợp đồng.
- `request_id`: liên kết với yêu cầu gốc.
- `status`: trạng thái cuối.
- `ok`: kết quả thành công theo quy tắc xác minh.
- `data`: dữ liệu kết quả.
- `evidence`: bằng chứng xác minh.
- `error`: lỗi có cấu trúc hoặc null.
- `duration_ms`: thời lượng thực thi.

Response thông thường là một JSON object. Dữ liệu chẩn đoán được xuất riêng qua stderr.

## 5. Trạng thái và ngữ nghĩa thành công

Các trạng thái kết quả chuẩn:

- `rejected`: yêu cầu không hợp lệ hoặc bị chính sách từ chối.
- `failed`: thao tác hoặc tác vụ thất bại.
- `unknown`: không đủ dữ liệu để kết luận.
- `executed_unverified`: thao tác đã được phát hành nhưng chưa xác minh được hậu điều kiện.
- `verified`: hậu điều kiện đã được xác minh bằng bằng chứng.

`ok` chỉ được phép là true khi trạng thái là `verified`.

Mã thoát CLI mục tiêu:

| Mã | Ý nghĩa |
|---:|---|
| 0 | Tác vụ hoàn thành và đã xác minh |
| 1 | Tác vụ thất bại |
| 2 | Yêu cầu hoặc tham số không hợp lệ |
| 3 | Từ chối bởi chính sách |
| 4 | Kết quả chưa xác định |
| 5 | Đã thực thi nhưng chưa xác minh |
| 6 | Lỗi môi trường hoặc adapter |

Mã thoát và Response JSON phải nhất quán. Pipeline không được suy diễn thành công chỉ từ việc tiến trình CLI kết thúc mà không có lỗi hệ thống.

## 6. Mô hình thực thi thống nhất

Luồng xử lý chuẩn:

Request → Validation → Planning → Observation → Reasoning → Execution → Verification → Response.

Application điều phối vòng đời tác vụ. Core xử lý logic tự động hóa. Adapter thực hiện giao tiếp với nền tảng. Verification đánh giá kết quả dựa trên trạng thái và bằng chứng quan sát.

Một Workflow có thể gồm nhiều hành động, nhưng mỗi hành động vẫn phải phân biệt rõ trạng thái phát lệnh và trạng thái xác minh.

## 7. Điều phối và giới hạn thực thi

Mọi tác vụ phải có giới hạn thời gian. Retry phải có giới hạn và phải xét tính an toàn khi lặp.

Không retry mù các hành động có tác dụng phụ như thanh toán, xóa dữ liệu, gửi biểu mẫu hoặc xác nhận giao dịch. Chỉ retry khi chính sách của thao tác cho phép và có căn cứ cho thấy việc lặp không gây tác dụng phụ ngoài ý muốn.

Workflow hỗ trợ điều kiện trước, điều kiện sau, timeout và kết quả từng bước. Kết quả toàn tác vụ phải giữ được quan hệ với kết quả từng bước.

## 8. Nguyên tắc an toàn và độ tin cậy

- Không chọn mục tiêu khi kết quả còn mơ hồ.
- Không dùng dữ liệu quan sát lỗi thời để phát hành hành động.
- Không coi OCR text đơn lẻ là bằng chứng về khả năng tương tác.
- Không coi gửi lệnh thành công là hoàn thành mục tiêu.
- Không cấp `verified` nếu thiếu bằng chứng hậu điều kiện.
- Không che giấu lỗi adapter dưới trạng thái thành công.
- Không để retry vượt giới hạn thời gian hoặc lặp hành động nguy hiểm.
- Mỗi adapter phải thể hiện rõ năng lực thực tế và giới hạn hỗ trợ.
- Core không phụ thuộc nền tảng cụ thể.
- Thay adapter không được buộc thay đổi logic nghiệp vụ Core.

## 9. Nền tảng và chiến lược mở rộng

Android là nền tảng đầu tiên.

Triển khai Android hiện tại sử dụng:
- ADB cho giao tiếp thiết bị và một số thao tác điều khiển.
- YADB cho UI hierarchy, screenshot và nhập văn bản.
- ADB (`adb shell input`) là control backend duy nhất; YADB đảm nhiệm UI hierarchy, screenshot và nhập văn bản.
- Python engine cho quan sát, nhận thức, hợp nhất, suy luận, điều phối và xác minh.

Các nền tảng khác như desktop hoặc browser là hướng mở rộng kiến trúc, chưa phải năng lực đã triển khai hoặc nghiệm thu.

Mỗi nền tảng mới phải cung cấp adapter tương ứng, đáp ứng Ports/Contracts và có kiểm thử độc lập trước khi được công bố hỗ trợ.

## 10. Kiến trúc đích và hiện trạng triển khai

Kiến trúc đích gồm Interface, Application, Core, Ports, Adapters, Contracts và Observability.

Source đã triển khai một phần ranh giới Ports/Adapters:

- `engine/ports.py` định nghĩa `DevicePort`, `ObservationPort`, `TextInputPort`, `ControlPort`.
- Android implementations nằm trong `engine/adapters/android/`.
- `engine/device.py`, `engine/yadb.py`, `engine/control_drivers.py` là compatibility re-export, không còn chứa implementation Android.
- `engine/actions.py` nhận `TextInputPort` và `ControlPort`.
- `engine/observation.py` nhận `ObservationPort`.

Stage 3 — Decouple Core from Android — đã hoàn tất và được kiểm thử:

- `engine/runtime.py` nhận `ObservationPort`, `TextInputPort`, `ControlPort` và diagnostics callback qua constructor.
- Runtime tạo `ObservationManager` và `ActionEngine` từ capability được inject; `doctor()` ủy quyền diagnostics callback.
- Runtime không tự tạo Android implementation, không import compatibility modules và không phụ thuộc `ControlDriverType`.
- Android composition nằm tại `engine/adapters/android/runtime_factory.py`; factory nhận `serial`, tạo `AdbDevice`, `YadbProvider` và `AdbControlDriver`, rồi inject các capability vào Runtime. ADB là control backend duy nhất.
- `bin/ui-auto` gọi `create_android_runtime(serial=args.serial)`. CLI vẫn giữ `--serial` và `--driver` vì tương thích giao diện; `--driver` chỉ chấp nhận `adb`. Factory không nhận tham số chọn driver.
- `tests/test_runtime_injection.py` kiểm thử fake Ports và ranh giới import bằng AST, gồm cả module lẫn symbol bị cấm.
- Kiểm thử Runtime bao gồm fake Ports và AST import-boundary, kiểm tra cả module lẫn symbol Android bị cấm.

Như vậy, dependency inversion tại composition boundary đã được triển khai trong Stage 3. Đây là hiện trạng đã xác minh của source, không phải tuyên bố rằng toàn bộ kiến trúc đích đã hoàn thành.

Stage 4 — Extract Application — đã được triển khai trong source hiện tại:

- `engine/application.py` định nghĩa `ApplicationRuntimePort` và `UiAutoApplication`, làm ranh giới use case độc lập nền tảng.
- Application sở hữu các use case `doctor`, `scan`, `find`, thao tác tương tác và `run_flow_file`; việc đọc/kiểm tra Flow file và gọi Flow engine được điều phối từ lớp này.
- `engine/flow.py` tiếp tục giữ `FlowRuntimeProtocol`, `load_and_validate_flow()` và `run_flow()` như năng lực Flow có thể tái sử dụng.
- `engine/runtime.py` không còn sở hữu `run_flow_file()` và không import Flow.
- `bin/ui-auto` khởi tạo `UiAutoApplication` quanh Android Runtime rồi ủy quyền các use case; composition Android vẫn nằm ở adapter factory.
- `tests/test_application.py` kiểm thử Application sở hữu việc nạp Flow file và điều phối thực thi bằng FakeRuntime.

Application không import Android implementation. Đây là kết quả tách ranh giới Application của Stage 4; không đồng nghĩa Contracts máy-máy, Thin CLI hoặc toàn bộ kiến trúc đích đã hoàn thành. Bản đồ phụ thuộc và trạng thái triển khai được ghi trong `Progress.md`.

### Stage 8 — Lightweight CLI Lifecycle Observability

Stage 8 bổ sung observability nhẹ tại ranh giới CLI, không tạo Observability Port xuyên Application/Core và không triển khai distributed tracing.

- `engine/observability.py` định nghĩa `ObservabilityEvent` và `StderrEventLogger`, xuất structured JSONL qua stderr.
- Event mang `event_name`, `request_id`, UTC timestamp, severity, `duration_ms` và metadata.
- Metadata chỉ nhận allowlist: `operation`, `status`, `stage`, `error_code`, `exit_code`.
- `UI_AUTO_LOG_LEVEL` hỗ trợ `off`, `error`, `info`; mặc định `info`.
- Logger hoạt động best-effort; lỗi ghi log không làm thay đổi kết quả tác vụ hoặc mã thoát.
- stdout chỉ chứa JSON Response; event và chẩn đoán nằm trên stderr.

### Stage 9 — Runtime Initialization Observability

Stage 9 bổ sung khả năng quan sát riêng giai đoạn khởi tạo Android Runtime tại ranh giới CLI.

- Phát `runtime_initialization_started` ngay trước `_create_android_runtime()`.
- Phát `runtime_initialization_completed` khi Runtime được tạo thành công.
- Phát `runtime_initialization_failed` khi khởi tạo thất bại.
- Đo riêng `duration_ms` bằng monotonic clock cho giai đoạn khởi tạo.
- `operation_started` tiếp tục chỉ được phát sau khi Runtime sẵn sàng.
- Khi khởi tạo thất bại, CLI ghi nhận event lỗi khởi tạo và `operation_failed`, sau đó vẫn phát JSON Response theo hợp đồng hiện có.
- Logger failure không làm thay đổi kết quả tác vụ hoặc exit code.
- Kiểm thử bao phủ thứ tự event thành công/thất bại, duration và cô lập lỗi logger.

Stage 9 đã PASS theo bằng chứng Local: 5 observability tests và toàn bộ 86 tests đều thành công.

Giới hạn còn lại: kiểm thử dùng FakeRuntime; chưa xác nhận hành vi trên Android Runtime thực của thiết bị. `request_id` chưa có validation/redaction độc lập; metadata vẫn được giới hạn bằng allowlist. Chưa có instrumentation xuyên Application/Core/Adapters hoặc distributed tracing.

## 11. Tiêu chuẩn nghiệm thu kiến trúc

Kiến trúc đạt yêu cầu khi:

1. Script có thể gửi JSON và nhận Response mà không phân tích văn bản tự do.
2. Người dùng vẫn gọi CLI trực tiếp được.
3. stdout chỉ chứa kết quả máy đọc được; stderr chứa chẩn đoán.
4. Mã thoát ổn định và nhất quán với Response.
5. Core không phụ thuộc công cụ hoặc thư viện riêng của Android.
6. Có thể thay adapter mà không sửa logic nghiệp vụ Core.
7. Kết quả `verified` luôn có bằng chứng.
8. Workflow có timeout, retry và điều kiện rõ ràng.
9. Core có thể được kiểm thử không cần thiết bị Android thật.
10. Lỗi Core được phân biệt với lỗi adapter.
11. Nền tảng mới có thể được bổ sung mà không phá vỡ hợp đồng cũ.

## 12. Quy ước quản trị hai sổ

- `Anchor.md` lưu kiến trúc nền, mục tiêu, phạm vi, ranh giới, quyết định kiến trúc và lý do.
- `Progress.md` lưu cấu trúc source, trách nhiệm module, quan hệ phụ thuộc, phạm vi kiểm thử, trạng thái Stage, khoảng cách kiến trúc và giới hạn UNKNOWN.
- Cả hai sổ là hồ sơ kiến trúc và kỹ thuật, không phải nhật ký Git, nhật ký thao tác hay bản sao output thực thi.
- Tuyệt đối không ghi commit SHA, HEAD SHA, blob SHA, file hash hoặc mã định danh Git thay đổi theo mỗi lần cập nhật. Các giá trị này sẽ lỗi thời ngay khi hồ sơ được commit/push và tạo commit mới.
- Trạng thái kiểm thử chỉ ghi kết quả kỹ thuật cần thiết như PASS/FAIL, phạm vi kiểm thử và số lượng test; không ghi mã SHA để nhận diện phiên bản.
- Chỉ cập nhật hồ sơ từ source Cloud đã đọc mới nhất và bằng chứng Local do người dùng cung cấp. Không dùng nội dung chat cũ thay cho hai sổ.
- Khi cập nhật, giữ nội dung ngắn gọn, loại bỏ trạng thái mâu thuẫn hoặc lỗi thời và không biến hồ sơ thành lịch sử thao tác.
