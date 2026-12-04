# Đặc tả use case ứng dụng Blockchain-R

Người dùng chọn một tài sản mã hóa để xem giá thị trường, giá hợp lý ước tính và mức chênh lệch giữa hai giá. Mỗi lần định giá gắn với một tài sản, một bộ dữ liệu có thời điểm xác định và bộ giả định dùng để tính.

## Tác nhân

| Tác nhân | Vai trò |
|---|---|
| Người dùng | Tra cứu tài sản, yêu cầu xem kết quả và kiểm tra căn cứ định giá. |
| CoinGecko | Hệ thống ngoài dự kiến cung cấp thông tin nhận dạng và dữ liệu thị trường. |
| DeFiLlama | Hệ thống ngoài dự kiến cung cấp dữ liệu giao thức như TVL, phí và doanh thu khi có. |

## UC01. Tra cứu tài sản

**Mục tiêu và điều kiện bắt đầu.** Người dùng mở màn hình tra cứu và nhập tên hoặc ký hiệu. Hệ thống có danh mục tài sản để tìm kiếm.

1. Hệ thống lọc danh mục theo từ khóa và hiển thị tên, ký hiệu cùng mạng hoặc giao thức để phân biệt.
2. Người dùng chọn một kết quả. Hệ thống lưu mã định danh của tài sản và hiển thị nhóm ngành nếu đã biết.
3. Nếu nhiều tài sản trùng ký hiệu, người dùng chọn theo thông tin nhận dạng. Nếu không có kết quả, hệ thống thông báo và cho sửa từ khóa.

**Kết quả.** Tài sản được chọn trở thành đối tượng của lần định giá. Khi đổi tài sản, các kết quả hiển thị phải thuộc tài sản vừa chọn.

## UC02. Thu thập dữ liệu

**Mục tiêu và điều kiện bắt đầu.** Khi bộ định giá yêu cầu dữ liệu, hệ thống dùng mã tài sản đã chọn để lấy đầu vào. CoinGecko và DeFiLlama tham gia khi cần truy vấn nguồn ngoài.

1. Kiểm tra bộ đệm của đúng tài sản và kỳ dữ liệu. Dùng lại dữ liệu còn hiệu lực trong 1.800 giây hoặc truy vấn nguồn tương ứng.
2. Ghép dữ liệu thị trường với dữ liệu giao thức bằng mã định danh đã đối chiếu. Thu thập giá, cung lưu hành, vốn hóa, FDV, khối lượng giao dịch trên chuỗi, phí, doanh thu và TVL theo mức độ sẵn có.
3. Ghi nhận nguồn, đơn vị, kỳ đo, thời điểm cập nhật và trạng thái của từng đầu vào. Phân biệt khối lượng giao dịch trên chuỗi dùng cho NVT với khối lượng giao dịch trên sàn.

**Ngoại lệ và kết quả.** Nếu API lỗi, hệ thống có thể hiển thị bản đệm gần nhất kèm thời điểm và trạng thái dữ liệu cũ. Trường thiếu, sai đơn vị hoặc chưa ghép được giao thức phải có lý do. UC03 nhận bộ dữ liệu và trạng thái của từng trường để quyết định phép tính nào thực hiện được.

## UC03. Ước tính giá hợp lý

**Mục tiêu và điều kiện bắt đầu.** Sau khi người dùng chọn tài sản và yêu cầu xem kết quả, hệ thống thực hiện UC02 rồi kiểm tra dữ liệu cho từng mô hình.

1. **NVT.** Nhân giá trị giao dịch trên chuỗi trong ngày với mốc NVT được chọn để ước tính vốn hóa theo hoạt động mạng.
2. **Định giá so sánh.** Nhân doanh thu giao thức quy đổi theo năm với P/S trung vị của nhóm cùng ngành.
3. **DCF.** Ước tính vốn hóa theo biểu thức `CF₀ × (1 + g) / (r − g)`, với doanh thu năm làm đại diện cho dòng tiền, giả định tăng trưởng 3% và chiết khấu 20%.
4. Gộp ba mức vốn hóa theo ma trận bên dưới. Tính hệ số phạt bằng `min(0.40, max(0, (FDV / vốn_hóa_thị_trường − 1.5) / 5))`. Nhân vốn hóa gộp với `1 − hệ_số_phạt`.
5. Theo quy ước đề xuất cho bản đầu, chia vốn hóa sau điều chỉnh cho cung lưu hành để thu được giá hợp lý trên mỗi đơn vị tài sản.

| Ngành | So sánh | NVT | DCF |
|---|---:|---:|---:|
| DEX | 35% | 25% | 40% |
| Lending | 35% | 20% | 45% |
| Layer 1 / Layer 2 | 20% | 60% | 20% |
| Oracle / Infra | 40% | 40% | 20% |

**Ngoại lệ và kết quả.** Nếu chưa rõ ngành, hệ thống yêu cầu người dùng chọn nhóm phù hợp trước khi gộp. Nếu thiếu đầu vào bắt buộc, mẫu số không hợp lệ hoặc một mô hình chưa tính được, hệ thống giữ các kết quả thành phần hợp lệ và báo nguyên nhân chưa có giá gộp. Khi đủ điều kiện, đầu ra gồm ba ước tính, trọng số, vốn hóa trước và sau pha loãng cùng giá hợp lý.

## UC04. So sánh giá

**Mục tiêu và điều kiện bắt đầu.** Hệ thống bổ sung phần so sánh vào kết quả khi có thị giá và giá hợp lý dương, cùng đơn vị tiền và cùng tài sản.

1. Tính `Spread (%) = (thị giá − giá hợp lý) / giá hợp lý × 100`.
2. Phân loại theo giá trị trước khi làm tròn. Spread dưới −20% thuộc vùng thấp. Từ −20% đến +20% thuộc vùng giá ước tính. Trên +20% đến +50% thuộc vùng cao. Trên +50% thuộc vùng rất cao.
3. Trả về Spread có dấu và nhãn tương ứng. Ví dụ minh họa, thị giá 12 USD và giá hợp lý 10 USD cho Spread bằng +20%, thuộc vùng giá ước tính.

**Ngoại lệ và kết quả.** Khi chưa đủ điều kiện so sánh, để trống Spread và nhãn phân loại. UC05 hiển thị nguyên nhân.

## UC05. Xem kết quả định giá

**Mục tiêu và điều kiện bắt đầu.** Người dùng yêu cầu xem kết quả của tài sản đã chọn.

1. Hệ thống thực hiện UC03, hiển thị tài sản, nhóm ngành, thời điểm dữ liệu, thị giá và giá hợp lý nếu tính được.
2. Khi đủ điều kiện, hệ thống bổ sung UC04. Người dùng xem Spread và nhãn phân loại cạnh hai mức giá.
3. Người dùng xem biểu đồ so sánh vốn hóa của ba mô hình và đối chiếu trọng số, mức phạt pha loãng, vốn hóa trước và sau điều chỉnh.
4. Người dùng mở phần dữ liệu đầu vào để kiểm tra nguồn, kỳ đo, đơn vị và giả định của lần tính.

**Ngoại lệ và kết quả.** Khi thiếu khối lượng trên chuỗi, giao diện ghi rõ NVT thiếu đầu vào, vẫn hiển thị định giá so sánh và DCF nếu đủ dữ liệu. Giá gộp và Spread để trống. Người dùng có thể quay lại tra cứu một tài sản khác.

## Biểu đồ use case tổng quát

![Biểu đồ use case tổng quát Blockchain-R](../assets/minh-hoa/use-case-tong-quat.png)

Đường liền biểu thị sự tham gia của tác nhân. Quan hệ «include» chỉ hành vi được gọi trong use case chính. Quan hệ «extend» chỉ phần so sánh giá được bổ sung vào màn hình kết quả khi có đủ hai mức giá hợp lệ.

Các quyết định cần chốt khi triển khai gồm nguồn khối lượng trên chuỗi, cách chọn mốc NVT trong dải 55–65, cách xác định P/S trung vị ngành, thời hạn dùng dữ liệu cũ và quy ước cung lưu hành để đổi vốn hóa thành giá.

[Tổng quan chức năng](tong-quan-chuc-nang-ung-dung.md) · [Tài liệu nội bộ](Tai_Lieu_Noi_Bo_Kien_Thuc_Blockchain_Va_Token.md)
