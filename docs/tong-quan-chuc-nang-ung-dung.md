# Tổng quan chức năng ứng dụng Blockchain-R

Blockchain-R giúp người dùng tra cứu một tài sản mã hóa, xem giá thị trường đang lệch bao nhiêu so với giá hợp lý ước tính và kiểm tra các yếu tố tạo ra kết quả. Bản đầu tập trung vào một luồng hoàn chỉnh trên giao diện web, từ chọn tài sản đến đọc kết quả và dữ liệu đầu vào.

## Luồng sử dụng chính

1. Người dùng tìm theo tên hoặc ký hiệu và chọn đúng tài sản. Kết quả tìm kiếm hiển thị mạng hoặc giao thức tương ứng khi có thông tin.
2. Ứng dụng lấy dữ liệu thị trường và dữ liệu giao thức, hiển thị nguồn, đơn vị và thời điểm cập nhật. Nhóm ngành được xác định và hiển thị trước khi tính.
3. Bộ định giá chạy NVT, định giá so sánh và DCF. Kết quả được gộp theo trọng số của nhóm ngành rồi điều chỉnh pha loãng.
4. Người dùng xem giá thị trường, giá hợp lý ước tính, Spread và phân loại theo ngưỡng. Phần chi tiết cho biết mỗi mô hình đóng góp bao nhiêu và dữ liệu nào còn thiếu.

## Chức năng cần có trong bản đầu

| Chức năng | Hành vi cần có | Phụ trách dự kiến |
|---|---|---|
| Tra cứu và định danh tài sản | Tìm theo tên hoặc ký hiệu. Dùng mã định danh của nguồn dữ liệu để tránh nhầm tài sản trùng ký hiệu. Đối chiếu đúng tài sản trên CoinGecko với giao thức trên DeFiLlama trước khi ghép dữ liệu. | Mã Khánh Linh, Trần Ngọc Lương |
| Lấy và lưu đệm dữ liệu | Nạp giá, vốn hóa, cung lưu hành, FDV, khối lượng on-chain, TVL, phí và doanh thu theo nhu cầu của mô hình. Lưu đệm kết quả trong 1.800 giây theo thiết kế nguồn. Khi nguồn lỗi, hiển thị thời điểm của bản dữ liệu gần nhất nếu còn dùng được. | Mã Khánh Linh |
| Phân loại lĩnh vực | Ánh xạ tài sản vào DEX, Lending, Layer 1/Layer 2 hoặc Oracle/Infra. Hiển thị ngành đã chọn và các trọng số tương ứng. Nếu chưa xác định được nhóm, yêu cầu chọn một nhóm hợp lệ trước khi tính kết quả gộp. | Nguyễn Thị Cẩm Ly |
| Tính từng mô hình | NVT dùng hoạt động giao dịch on-chain. Định giá so sánh dùng doanh thu quy đổi theo năm và P/S trung vị ngành. DCF dùng dữ liệu doanh thu và giả định tăng trưởng, chiết khấu. Mỗi mô hình trả về vốn hóa ước tính hoặc lý do chưa tính được. | Nguyễn Thị Cẩm Ly |
| Gộp kết quả và điều chỉnh pha loãng | Gộp vốn hóa từ ba mô hình theo trọng số ngành, sau đó áp dụng hệ số pha loãng dựa trên FDV/vốn hóa. Hiển thị vốn hóa trước điều chỉnh, tỷ lệ phạt và vốn hóa sau điều chỉnh. | Nguyễn Thị Cẩm Ly |
| Tính giá và Spread | Quy đổi vốn hóa sau điều chỉnh thành mức giá trên một đơn vị tài sản theo quy ước nguồn cung đã chốt. Tính `Spread = (giá thị trường − giá hợp lý) / giá hợp lý × 100%` và gắn nhãn theo ngưỡng. | Nguyễn Thị Cẩm Ly |
| Hiển thị và giải thích kết quả | Hiển thị giá thị trường, giá hợp lý ước tính, Spread và nhãn phân loại. Dùng biểu đồ cột để so sánh các ước tính vốn hóa cùng đơn vị. Bảng chi tiết hiển thị dữ liệu, kỳ đo, công thức, giả định và trọng số đã áp dụng. | Trần Ngọc Lương |
| Phản hồi khi dữ liệu thiếu hoặc lỗi | Hiển thị trường bị thiếu, nguồn lỗi hoặc dữ liệu đã cũ, cùng ảnh hưởng tới kết quả. Giữ các kết quả thành phần còn tính được. Khi thiếu đầu vào bắt buộc, để trống kết quả gộp và nhãn Spread đến khi có dữ liệu hợp lệ. | Cả nhóm theo từng lớp |

Phân công hiện hành và tiêu chí bàn giao được ghi trong [bản phân chia công việc](phan-chia-cong-viec.md).

## Quy tắc định giá cần hiển thị

Trọng số ngành dùng cho ba ước tính vốn hóa. Hệ số pha loãng được áp dụng sau bước gộp, bắt đầu tăng khi FDV/vốn hóa vượt 1,5 lần và có mức trần 40%.

| Nhóm ngành | Định giá so sánh | NVT | DCF |
|---|---:|---:|---:|
| DEX | 35% | 25% | 40% |
| Lending | 35% | 20% | 45% |
| Layer 1/Layer 2 | 20% | 60% | 20% |
| Oracle/Infra | 40% | 40% | 20% |

Nhãn giao diện dưới đây diễn giải các khoảng Spread theo vị trí của giá thị trường so với giá ước tính.

| Khoảng Spread | Nhãn hiển thị đề xuất |
|---|---|
| Nhỏ hơn −20% | Thấp hơn vùng giá ước tính |
| Từ −20% đến +20%, gồm hai đầu mút | Trong vùng giá ước tính |
| Trên +20% đến +50%, gồm +50% | Cao hơn vùng giá ước tính |
| Trên +50% | Cao hơn nhiều so với vùng giá ước tính |

## Quyết định cần chốt khi triển khai

- **Giá trên một đơn vị tài sản.** Đề xuất dùng cung lưu hành nếu vốn hóa hợp lý được định nghĩa trên cùng cơ sở với vốn hóa lưu hành. Bộ định giá cần dùng cùng đơn vị tiền và từ chối phép chia khi nguồn cung hoặc giá hợp lý bằng 0.
- **Đầu vào và mốc tham chiếu của NVT.** Xác định nguồn khối lượng on-chain, cách chọn một mốc từ dải 55–65, và dữ liệu lịch sử tối thiểu cho NVT Signal 90 ngày. Thể hiện rõ khối lượng ngày dùng để ước tính vốn hóa và bình quân 90 ngày dùng cho chỉ báo.
- **Nhóm so sánh và dòng tiền.** Chốt danh sách tài sản đồng cấp, kỳ dữ liệu và cách tính P/S trung vị. Làm rõ doanh thu nào được dùng cho DCF và cách diễn giải giá trị mà người nắm giữ tài sản có thể nhận được. Ghi rõ giả định tăng trưởng 3% và chiết khấu 20% theo tài liệu nguồn.
- **Dữ liệu và cấu hình khuyết.** Xác định tuổi tối đa của dữ liệu lưu đệm khi API lỗi, cách xác định FDV cho tài sản thiếu nguồn cung tối đa và điều kiện để báo cáo kết quả một phần.

## Kiểm tra bản đầu

- Chọn một tài sản có bộ dữ liệu đầy đủ và dùng một phép tính tay để đối chiếu từng mô hình, kết quả gộp, hệ số phạt, giá ước tính và Spread.
- Kiểm tra các mốc Spread −20%, +20% và +50%, cùng các trường hợp tỷ lệ FDV/vốn hóa bằng 1,5 và chạm trần phạt.
- Thử hai tài sản trùng ký hiệu và kiểm tra ứng dụng ghép đúng nguồn thị trường với giao thức.
- Thử các tình huống API giới hạn lượt gọi, nguồn thiếu doanh thu hoặc khối lượng on-chain, dữ liệu lưu đệm đã cũ và giá hợp lý không hợp lệ. Kiểm tra kết quả nào còn hiển thị và nguyên nhân mà giao diện báo cho người dùng.

## Mở rộng sau bản đầu

So sánh nhiều tài sản theo cùng tiêu chí, lưu lịch sử lần định giá và xuất kết quả để phục vụ phân tích. Biểu đồ radar năm trục có thể bổ sung khi nhóm đã xác định được năm chỉ số và cách chuẩn hóa chúng về cùng thang đo.

[Tài liệu nội bộ Blockchain-R](/home/minh/Documents/ChatGPT/Blockchain-R/docs/Tai_Lieu_Noi_Bo_Kien_Thuc_Blockchain_Va_Token.md)
