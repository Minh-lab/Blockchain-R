# Phân chia công việc nhóm Blockchain-R

Cả nhóm dùng chung **khung giao diện** (thanh bên chọn token, tìm kiếm, điều hướng) và chia đều **4 mảng chức năng hiện tại** của ứng dụng theo thứ tự **Lương → Linh → Minh → Ly**. Mỗi thành viên phụ trách cả phần xử lý dữ liệu/blockchain lẫn phần hiển thị tương ứng.

| Nội dung | Trần Ngọc Lương | Mã Khánh Linh | Nguyễn Minh | Nguyễn Thị Cẩm Ly |
|---|---|---|---|---|
| Chức năng hiện tại | **Mô hình định giá & Giá hợp lý** | **Dữ liệu token, API & `NVT`** | **Trọng số ngành, Spread & Theo dõi** | **Tổng quan giá & Pha loãng** |
| Xử lý bên trong | Công thức `DCF`, `So sánh ngành`, gộp vốn hóa theo trọng số và tính giá hợp lý (`engine.py`) | Dữ liệu 4 token (`UNI`, `AAVE`, `ETH`, `LINK`), API FastAPI, công thức `NVT` và xử lý thiếu dữ liệu | Ma trận trọng số 4 ngành (`DEX`, `Lending`, `Layer 1`, `Oracle / Infra`), 4 ngưỡng `Spread`, lưu danh sách theo dõi (`localStorage`) | Chuỗi giá 90 ngày (`illustrative_history`), kiểm tra tỷ lệ `FDV / Vốn hóa` và mức phạt pha loãng (tối đa `40%`) |
| Hiển thị trên web | Trang/tab *Mô hình định giá* (tên mô hình, cơ sở tính, trọng số, vốn hóa ước tính) | Bảng *Dữ liệu đầu vào*, trạng thái đang tải và lỗi kết nối, thông báo `null` khi thiếu dữ liệu (`LINK`) | Trang/tab *So sánh ngành*, nhãn đánh giá `Spread`, cảnh báo thiếu `NVT` và trang *Danh sách theo dõi* | 4 thẻ chỉ số (*Giá thị trường*, *Giá hợp lý*, *Chênh lệch giá*, *Hệ số pha loãng*) và biểu đồ giá 7/30/90 ngày |
| Tiêu chí đạt | Tính đúng `DCF`, `So sánh ngành` và giá hợp lý theo đơn vị tỷ USD; không gộp giá khi thiếu `NVT` | API trả đúng JSON từng token, trả 404 với mã lạ, tính đúng `NVT`, giữ `null` khi thiếu dữ liệu | Tổng trọng số mỗi ngành bằng `100%`, gán đúng nhãn `Spread`, lưu được danh sách theo dõi | Đổi token cập nhật đúng 4 thẻ và đường giá hợp lý; mức phạt đúng công thức, không quá `40%` |

## Phối hợp chung

1. **Chốt khung và JSON:** Cả nhóm dùng chung cấu trúc giao diện khung và định dạng `/api/tokens/{symbol}` theo [quy ước khung giao diện và JSON](quy-uoc-khung-giao-dien-va-json.md).
2. **Làm song song 4 chức năng:** Mỗi thành viên hoàn thiện phần xử lý và hiển thị của mảng mình.
3. **Ghép nối và kiểm thử:** Chạy Docker Compose và kiểm tra chéo trên 4 token `UNI`, `AAVE`, `ETH`, `LINK`.

[Tổng quan chức năng](tong-quan-chuc-nang-ung-dung.md) · [Kiến trúc ứng dụng](cong-nghe-va-to-chuc-he-thong.md)
