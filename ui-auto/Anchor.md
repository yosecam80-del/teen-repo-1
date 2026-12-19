# Anchor.md — Kiến trúc nền `ui-auto`

## 1. Tổng quan hệ thống

`ui-auto` là nền tảng tự động hóa giao diện Android, được triển khai bằng Python trên môi trường Termux không root. Hệ thống cung cấp một giao diện điều khiển thống nhất cho việc quan sát trạng thái giao diện, nhận diện mục tiêu, phát thao tác tương tác và xác minh kết quả.

Kiến trúc kết hợp ba nhóm năng lực:

- **YADB:** thu thập cây giao diện, ảnh màn hình và nhập văn bản Unicode.
- **ADB / UI2:** phát thao tác tương tác trên thiết bị Android.
- **Flow:** mô hình hóa chuỗi thao tác thành kịch bản có cấu trúc, điều kiện và kết quả từng bước.

Lớp ứng dụng phía trên không phụ thuộc trực tiếp vào chi tiết triển khai của từng công cụ. `UiAutoRuntime` đóng vai trò điểm điều phối, kết nối các lớp thành một pipeline xử lý thống nhất.

## 2. Ranh giới và trách nhiệm kiến trúc

### 2.1. Thiết bị và giao tiếp

`AdbDevice` là lớp giao tiếp thiết bị. Lớp này đóng gói việc gọi ADB, thực thi shell command, truyền tệp, thu thập danh sách thiết bị và phân giải serial.

Khi serial không được cung cấp tường minh, cơ chế phân giải thiết bị sử dụng địa chỉ IPv4 của `wlan0` kết hợp cổng TCP ADB đã cấu hình, sau đó đối chiếu endpoint với danh sách thiết bị đang online.

`CommandResult` biểu diễn kết quả ở tầng thực thi lệnh, bao gồm câu lệnh, mã thoát, stdout, stderr, thời lượng và trạng thái timeout.

### 2.2. Tầng quan sát và nhập liệu YADB

`YadbProvider` là adapter cho YADB. Phạm vi chức năng gồm:

- Trích xuất UI hierarchy dưới dạng XML.
- Chụp ảnh màn hình.
- Nhập văn bản Unicode.
- Xóa nội dung trường nhập liệu.

YADB không phải bộ điều khiển thao tác chạm. Tầng này tạo dữ liệu quan sát và xử lý nhập văn bản; các thao tác tương tác tọa độ thuộc một nhánh kiến trúc khác.

### 2.3. Tầng điều khiển ADB và UI2

`ControlDriver` là giao diện trừu tượng cho thao tác tương tác. Hai triển khai cụ thể là:

- `AdbControlDriver`: phát thao tác qua ADB shell input.
- `Ui2ControlDriver`: phát thao tác thông qua thư viện `uiautomator2`.

Hai driver cung cấp cùng nhóm thao tác như tap, long-press, swipe và keyevent. Việc lựa chọn driver được biểu diễn bằng `ControlDriverType`.

Tầng điều khiển nhận dữ liệu tương tác đã được xác định từ các lớp phía trên. Nó không đóng vai trò thu thập UI hierarchy hoặc tự tìm kiếm selector.

### 2.4. Tầng biểu diễn dữ liệu

`contracts.py` định nghĩa các kiểu dữ liệu dùng chung giữa các lớp:

- `CommandResult`: kết quả gọi lệnh ở tầng thiết bị.
- `Bounds`: hình chữ nhật tọa độ của đối tượng giao diện.
- `Node`: đối tượng UI đã được biểu diễn thành cấu trúc dữ liệu.
- `TargetCandidate`: ứng viên mục tiêu được đánh giá.
- `Snapshot`: trạng thái quan sát tại một thời điểm.
- `ActionResult`: kết quả của một hành động UI.
- `ActionStatus`: trạng thái xử lý hành động.
- `BranchStatus`: trạng thái từng nhánh thu thập dữ liệu.
- `Provenance`: nguồn gốc dữ liệu nhận diện.

`ActionResult` phân biệt hành động bị từ chối, thất bại, chưa xác định, đã thực thi nhưng chưa xác minh và đã xác minh. Trạng thái `VERIFIED` gắn với bằng chứng xác minh cụ thể thông qua `verified_by`.

### 2.5. Tầng nhận thức giao diện

Tầng nhận thức chuyển dữ liệu thô từ Snapshot thành danh sách Node có cấu trúc.

`perception.py` xử lý ba dạng dữ liệu:

- UI hierarchy XML từ YADB.
- OCR trên ảnh màn hình do YADB tạo.
- Template matching trên ảnh màn hình do YADB tạo.

Mỗi Node mang thông tin về nguồn gốc, nội dung, tọa độ và các thuộc tính nhận diện có thể xác định.

`fusion.py` hợp nhất các Node tương ứng giữa cây XML và kết quả OCR/Template. Quá trình hợp nhất dựa trên quan hệ hình học và độ chồng lấp vùng hiển thị, đồng thời giữ lại nguồn gốc dữ liệu và các thuộc tính có căn cứ.

### 2.6. Tầng suy luận và chọn mục tiêu

`reasoning.py` biểu diễn điều kiện tìm kiếm qua `Selector` và đánh giá các Node để tạo `SelectionResult`.

Việc đánh giá có thể dựa trên văn bản, biểu thức chính quy, resource ID, content description, trạng thái clickable và enabled.

Kết quả lựa chọn phân biệt trường hợp không tìm thấy mục tiêu, tìm được một mục tiêu và có nhiều ứng viên gây mơ hồ. Dữ liệu Snapshot cũng được xét theo tuổi để nhận diện quan sát lỗi thời.

### 2.7. Tầng hành động

`ActionEngine` kết nối `YadbProvider` với `ControlDriver`.

Các thao tác tương tác như tap, long-press, swipe và keyevent được chuyển qua driver điều khiển. Nhập văn bản và xóa trường nhập được chuyển qua YADB.

Kết quả phát thao tác ban đầu phản ánh trạng thái thực thi ở tầng adapter. Bản thân việc phát lệnh thành công chưa đồng nghĩa giao diện đã đạt trạng thái mong đợi.

### 2.8. Tầng xác minh

`verification.py` chịu trách nhiệm đánh giá hậu điều kiện của hành động.

Các cơ chế xác minh gồm:

- So sánh Snapshot trước và sau thao tác.
- Kiểm tra sự xuất hiện hoặc biến mất của Selector.
- Theo dõi điều kiện theo thời gian thông qua cơ chế polling.

Đây là tầng duy nhất trong kiến trúc được phép cấp trạng thái `VERIFIED`. Bằng chứng xác minh được gắn vào `ActionResult`, giúp phân biệt rõ việc gửi thao tác với việc xác nhận hiệu ứng trên giao diện.

## 3. Mô hình Snapshot và dữ liệu UI

`Snapshot` là đơn vị quan sát giao diện tại một thời điểm. Nó liên kết định danh phiên quan sát, thời gian, serial thiết bị, kích thước màn hình, hướng màn hình và trạng thái các nhánh dữ liệu.

Một Snapshot có thể chứa:

- XML hierarchy và trạng thái thu thập XML.
- Ảnh màn hình và trạng thái thu thập ảnh.
- Hash XML phục vụ so sánh thay đổi.
- Thông tin hình học và định danh phiên quan sát.

Từ Snapshot, Perception tạo Node. Node được Fusion hợp nhất thành tập đối tượng giao diện có nguồn gốc dữ liệu rõ ràng. Reasoning sử dụng tập Node này để đánh giá Selector và xác định mục tiêu tương tác.

## 4. Các luồng xử lý kiến trúc

### 4.1. Luồng quan sát

Thiết bị → AdbDevice → YadbProvider → ObservationManager → Snapshot → Perception → Node → Fusion → tập Node hợp nhất.

### 4.2. Luồng tìm kiếm mục tiêu

Snapshot → Perception → Fusion → Selector → Reasoning → SelectionResult → TargetCandidate.

### 4.3. Luồng tương tác có xác minh

Snapshot trước thao tác → xác định mục tiêu → ActionEngine → ControlDriver hoặc YADB input → Snapshot sau thao tác → Verification → ActionResult cuối cùng.

### 4.4. Luồng nhập văn bản

Runtime → ActionEngine → YadbProvider → YADB keyboard input. Khi yêu cầu xóa nội dung trước khi nhập, YADB thực hiện nhánh clear trước nhánh input.

### 4.5. Luồng tự động hóa nhiều bước

Flow JSON → kiểm tra cấu trúc → Flow Engine → UiAutoRuntime → các hành động riêng lẻ → hậu điều kiện → kết quả từng bước và kết quả toàn Flow.

## 5. Điều phối runtime

`UiAutoRuntime` là lớp phối hợp trung tâm của engine. Nó khởi tạo các adapter thiết bị, lớp quan sát, lớp hành động và driver điều khiển; đồng thời kết nối Perception, Fusion, Reasoning, Navigation, Verification và Flow.

Runtime cung cấp các năng lực cấp cao:

- Kiểm tra khả năng sẵn sàng của môi trường.
- Thu thập và biểu diễn trạng thái UI.
- Tìm kiếm mục tiêu theo Selector.
- Tìm mục tiêu qua nhiều vùng cuộn.
- Thực thi thao tác UI và xác minh kết quả.
- Chờ một điều kiện giao diện.
- Thực thi Flow JSON.

CLI là lớp giao tiếp bên ngoài Runtime. Nó phân tích tham số đầu vào, chuyển yêu cầu thành lời gọi Runtime và biểu diễn kết quả dưới dạng JSON.

## 6. Các quyết định kiến trúc có ý nghĩa nền tảng

### 6.1. Tách quan sát khỏi điều khiển

Quan sát giao diện và phát thao tác tương tác là hai trách nhiệm độc lập. YADB cung cấp dữ liệu giao diện và nhập văn bản; ADB/UI2 cung cấp thao tác điều khiển. Sự phân tách này giúp mỗi adapter có phạm vi trách nhiệm và hợp đồng rõ ràng.

### 6.2. Tách thực thi khỏi xác minh

Kết quả thực thi ở tầng driver không đại diện cho trạng thái cuối cùng của ứng dụng. Verification đánh giá trạng thái giao diện sau hành động và là nguồn phát sinh kết quả xác minh.

### 6.3. Dữ liệu nhận diện có nguồn gốc

Node giữ thông tin Provenance để phân biệt dữ liệu từ XML, OCR, Template và dữ liệu hợp nhất. Những thuộc tính không được nguồn dữ liệu chứng minh, chẳng hạn khả năng tương tác của một vùng OCR độc lập, không được xem như dữ kiện đã xác nhận.

### 6.4. Điều khiển qua hợp đồng chung

ADB và UI2 triển khai cùng một giao diện ControlDriver. Runtime và ActionEngine làm việc với hợp đồng này thay vì phụ thuộc trực tiếp vào chi tiết từng driver.

### 6.5. Tự động hóa dựa trên hậu điều kiện

Flow mô hình hóa các bước thao tác cùng điều kiện trước/sau, thời hạn và số lần thử. Điều này liên kết tự động hóa nhiều bước với cùng cơ chế ActionResult và Verification của thao tác đơn.

## 7. Ranh giới kiến trúc và phạm vi hệ thống

`ui-auto` là tầng tự động hóa giao diện Android, không phải framework quản lý toàn bộ hệ điều hành. Hệ thống sử dụng các công cụ và thư viện bên ngoài thông qua adapter, trong khi phần nhận thức, suy luận, điều phối, xác minh và mô hình Flow nằm trong engine Python.

Cấu trúc này phân tách rõ bốn miền trách nhiệm: giao tiếp thiết bị, nhận thức giao diện, điều khiển hành động và điều phối tự động hóa.
