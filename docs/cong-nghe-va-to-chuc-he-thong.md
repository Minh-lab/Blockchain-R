# Công nghệ và cách tổ chức hệ thống Blockchain-R

Hệ thống Blockchain-R được tổ chức thành ba lớp gọn nhẹ: giao diện web hiển thị kết quả, máy chủ API tiếp nhận yêu cầu và bộ xử lý định giá bằng Python. Cách tách lớp này giúp từng thành viên có thể phát triển và kiểm tra độc lập phần việc của mình.

| Thành phần | Công nghệ | Nhiệm vụ chính |
|---|---|---|
| Giao diện người dùng | React, shadcn/ui, Tailwind CSS | Hiển thị bảng điều khiển, tìm kiếm token, chuyển trang và lưu danh sách theo dõi trên trình duyệt |
| Biểu đồ | Recharts | Vẽ đường giá mô phỏng theo khung 7/30/90 ngày và đường tham chiếu giá hợp lý hiện tại |
| Máy chủ API | Python, FastAPI, Uvicorn | Cung cấp các đường dẫn `/api/health`, `/api/tokens`, `/api/tokens/{symbol}` và phục vụ giao diện đã đóng gói |
| Dữ liệu và định giá | Python (`app/data/`, `app/valuation/`) | Lưu bộ dữ liệu mẫu bốn token và tính ba mô hình định giá, trọng số ngành cùng mức phạt pha loãng |
| Đóng gói và vận hành | Vite, Docker, Docker Compose | Vite biên dịch mã nguồn React thành tệp tĩnh để FastAPI phục vụ chung trong một container |
| Quản lý mã nguồn | Git và GitHub | Lưu trữ mã nguồn, theo dõi thay đổi và ghép nối công việc giữa các thành viên |

## Luồng xử lý một yêu cầu

1. Khi người dùng chọn một token (ví dụ `UNI`), giao diện React gửi yêu cầu đến đường dẫn `/api/tokens/UNI` trên FastAPI.
2. FastAPI lấy dữ liệu tương ứng trong `app/data/demo.py` rồi chuyển sang hàm `evaluate` trong `app/valuation/engine.py`.
3. Hàm `evaluate` tính lần lượt ba mô hình (so sánh ngành, NVT, DCF), gộp theo trọng số của ngành `DEX`, tính hệ số phạt pha loãng, quy đổi ra giá hợp lý và `Spread`, rồi trả toàn bộ kết quả dạng JSON về giao diện.
4. Với trường hợp thiếu dữ liệu đầu vào như `LINK` (chưa có khối lượng giao dịch on-chain), hệ thống vẫn trả kết quả của hai mô hình so sánh ngành và DCF, đồng thời để trống giá gộp và `Spread` để giao diện thông báo rõ nguyên nhân cho người dùng.

Ở giai đoạn mở rộng tiếp theo, lớp dữ liệu dự kiến kết nối trực tiếp tới CoinGecko và DeFiLlama thay cho bộ dữ liệu minh họa hiện tại.

[Tổng quan chức năng](tong-quan-chuc-nang-ung-dung.md) · [Phân chia công việc](phan-chia-cong-viec.md)
