# Tổng quan chức năng ứng dụng Blockchain-R

Blockchain-R giúp người dùng tra cứu một tài sản mã hóa (token), xem giá thị trường hiện tại đang cao hay thấp hơn bao nhiêu so với giá hợp lý ước tính và kiểm tra toàn bộ số liệu tạo nên kết quả đó. Ứng dụng được thiết kế theo hướng trực quan: người dùng chỉ cần chọn token, mọi bước thu thập dữ liệu, tính toán mô hình và đối chiếu sai lệch giá đều diễn ra tự động trên một màn hình web.

## Cách ứng dụng hoạt động

Luồng sử dụng chính của hệ thống gồm bốn bước nối tiếp nhau:

1. **Chọn token cần xem:** Người dùng tìm theo tên hoặc ký hiệu (`UNI`, `AAVE`, `ETH`, `LINK`) rồi chọn đúng tài sản muốn phân tích.
2. **Nạp dữ liệu và nhận diện lĩnh vực:** Hệ thống lấy giá thị trường, cung lưu hành, doanh thu giao thức, giao dịch trên chuỗi (on-chain), tổng giá trị khóa (total value locked, TVL) và định giá pha loãng hoàn toàn (fully diluted valuation, FDV), đồng thời gắn token vào đúng nhóm ngành.
3. **Tính toán theo ba mô hình:** Bộ định giá chạy lần lượt ba mô hình gồm định giá so sánh ngành, giá trị mạng trên khối lượng giao dịch (Network Value to Transactions, NVT) và dòng tiền chiết khấu (Discounted Cash Flow, DCF), sau đó gộp theo trọng số của ngành và trừ mức phạt pha loãng.
4. **Hiển thị kết quả và giải thích:** Giao diện hiển thị giá thị trường, giá hợp lý, phần trăm chênh lệch (`Spread`), biểu đồ giá và các bảng chi tiết để người dùng biết từng mô hình đóng góp bao nhiêu hoặc dữ liệu nào đang bị thiếu.

## Các chức năng chính

Bảng dưới đây tóm tắt các chức năng của ứng dụng cùng phần việc tương ứng của bốn thành viên trong nhóm.

| Chức năng | Mô tả đơn giản | Phụ trách |
|---|---|---|
| Khung giao diện chung và tra cứu token | Thanh bên, hộp thoại tìm kiếm token, thanh tiêu đề, điều hướng trang và định dạng số liệu thống nhất. | Cả nhóm dùng chung |
| Thị trường token, pha loãng và biểu đồ giá | Phân tích cung lưu hành, FDV, mức phạt pha loãng, 4 thẻ chỉ số chính và biểu đồ giá 7/30/90 ngày kèm đường giá hợp lý. | Nguyễn Thị Cẩm Ly |
| Dữ liệu on-chain, giao thức DeFi và API | Chuẩn hóa dữ liệu giao thức (`UNI`, `AAVE`, `ETH`, `LINK`), doanh thu, giao dịch on-chain, TVL, API FastAPI, mô hình `NVT`, bảng *Dữ liệu đầu vào* và trạng thái đang tải, lỗi kết nối. Giai đoạn mở rộng dự kiến kết nối CoinGecko và DeFiLlama. | Mã Khánh Linh |
| Kinh tế học ngành blockchain, Spread và theo dõi | Trọng số bốn lĩnh vực (`DEX`, `Lending`, `Layer 1`, `Oracle / Infra`), phân loại bốn ngưỡng `Spread`, xử lý thiếu dữ liệu `NVT` và *Danh sách theo dõi* token. | Nguyễn Minh |
| Mô hình định giá token và giá hợp lý | Mô hình `So sánh ngành` và `DCF`, gộp ba mô hình theo trọng số ngành, quy đổi giá hợp lý và bảng *Mô hình định giá*. | Trần Ngọc Lương |

Chi tiết phân công theo năng lực của từng thành viên được trình bày trong [bản phân chia công việc](phan-chia-cong-viec.md).

## Quy tắc định giá trong hệ thống

Để dễ hiểu cách hệ thống ra được con số *Giá hợp lý*, quy trình tính gồm ba bước gọn như sau:

1. **Ước tính vốn hóa theo từng mô hình:**
   - **So sánh ngành:** Lấy doanh thu giao thức mỗi năm nhân với hệ số `P/S` trung vị của nhóm ngành.
   - **NVT:** Lấy giá trị giao dịch on-chain mỗi ngày nhân với mốc NVT (dải tham chiếu 55–65; bản demo dùng 60).
   - **DCF:** Ước tính theo công thức dòng tiền tăng trưởng đều `CF₀ × (1 + g) / (r − g)`, lấy doanh thu năm làm đại diện dòng tiền, với giả định tăng trưởng 3% và chiết khấu 20%.
2. **Gộp theo trọng số ngành và trừ pha loãng:** Ba mức vốn hóa được nhân với tỷ trọng tương ứng của lĩnh vực trong bảng dưới đây. Sau đó, nếu tỷ lệ `FDV / vốn hóa thị trường` vượt quá 1,5 lần, hệ thống áp dụng mức phạt pha loãng tăng dần và tối đa 40%.
3. **Quy đổi ra giá hợp lý và tính `Spread`:** Chia vốn hóa sau điều chỉnh cho cung lưu hành để ra *Giá hợp lý* của một token, rồi tính chênh lệch theo công thức `Spread = (giá thị trường − giá hợp lý) / giá hợp lý × 100%`. Nếu thiếu một mô hình bắt buộc (như `LINK` thiếu dữ liệu để tính NVT), hệ thống vẫn hiển thị các mô hình tính được nhưng để trống giá hợp lý gộp và `Spread`.

| Nhóm ngành | Định giá so sánh | NVT | DCF |
|---|---:|---:|---:|
| DEX | 35% | 25% | 40% |
| Lending | 35% | 20% | 45% |
| Layer 1 / Layer 2 | 20% | 60% | 20% |
| Oracle / Infra | 40% | 40% | 20% |

Khoảng giá trị `Spread` được quy đổi thành bốn nhãn dễ đọc trên giao diện:

| Khoảng Spread | Nhãn hiển thị trên giao diện |
|---|---|
| Nhỏ hơn −20% | Thấp hơn vùng giá ước tính |
| Từ −20% đến +20%, gồm hai đầu mút | Trong vùng giá ước tính |
| Trên +20% đến +50%, gồm +50% | Cao hơn vùng giá ước tính |
| Trên +50% | Cao hơn nhiều so với vùng ước tính |

## Phạm vi bản demo và hướng mở rộng

Bản demo hiện tại dùng dữ liệu tĩnh đặt sẵn trong Python cho bốn token để bảo đảm kết quả ổn định khi chạy thử trên Docker và localhost. Ở giai đoạn tiếp theo, hệ thống dự kiến bổ sung kết nối trực tiếp tới CoinGecko (dữ liệu thị trường) và DeFiLlama (TVL, phí, doanh thu giao thức), kèm cơ chế lưu đệm 1.800 giây và bảng so sánh nhiều token cùng lúc.

[Tài liệu nội bộ Blockchain-R](/home/minh/Documents/ChatGPT/Blockchain-R/docs/Tai_Lieu_Noi_Bo_Kien_Thuc_Blockchain_Va_Token.md)
