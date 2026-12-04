# Blockchain-R

Blockchain-R là ứng dụng web giúp người dùng tra cứu một token và kiểm tra xem giá thị trường hiện tại đang cao hơn hay thấp hơn bao nhiêu so với giá hợp lý ước tính. Hệ thống kết hợp ba mô hình định giá, áp dụng trọng số theo lĩnh vực và điều chỉnh pha loãng, đồng thời hiển thị đầy đủ dữ liệu đầu vào để người dùng đối chiếu.

Bản demo hiện sử dụng dữ liệu minh họa cho bốn token gồm `UNI`, `AAVE`, `ETH` và `LINK`. Chuỗi giá 90 ngày là dữ liệu mô phỏng, còn đường nét đứt trên biểu đồ thể hiện mức giá hợp lý tại kỳ định giá hiện tại.

## Chức năng chính của ứng dụng

- **Tìm kiếm và chọn token:** Chọn nhanh token ở thanh bên hoặc tìm theo tên và ký hiệu (`UNI`, `AAVE`, `ETH`, `LINK`).
- **Tổng quan chỉ số:** Hiển thị bốn thẻ chính gồm *Giá thị trường*, *Giá hợp lý*, *Chênh lệch giá* (`Spread`) kèm nhãn đánh giá, và *Hệ số pha loãng*.
- **Biểu đồ diễn biến giá:** Xem giá mô phỏng theo khung 7, 30 hoặc 90 ngày và so sánh trực quan với đường giá hợp lý.
- **Bảng giải thích chi tiết:** Chuyển đổi giữa ba góc nhìn *Mô hình định giá*, *Dữ liệu đầu vào* và *Trọng số ngành* để xem cách tính từng con số.
- **Danh sách theo dõi:** Đánh dấu các token quan tâm để lưu trên trình duyệt và mở lại nhanh.
- **Xử lý khi thiếu dữ liệu:** Với `LINK` (đang thiếu khối lượng giao dịch on-chain), hệ thống giữ nguyên các mô hình còn tính được và thông báo rõ lý do chưa có giá hợp lý gộp.

## Chạy với Docker

Từ thư mục gốc có tệp `compose.yaml`, chạy lệnh sau:

```bash
docker compose up --build -d --wait
```

Sau khi khởi động, mở [dashboard](http://localhost:8501) hoặc [tài liệu API](http://localhost:8501/api/docs). Có thể đổi cổng bằng `APP_PORT=8502 docker compose up --build -d --wait`, xem nhật ký bằng `docker compose logs -f web` và dừng bằng `docker compose down`. Khi sửa mã nguồn, chạy lại lệnh kèm `--build`.

## Cấu trúc thư mục

| Vị trí | Nội dung |
|---|---|
| `frontend/` | Giao diện React, thành phần shadcn/ui, biểu đồ Recharts và cấu hình Vite |
| `app/api.py` | Máy chủ FastAPI cung cấp API JSON và phục vụ giao diện đã đóng gói |
| `app/data/`, `app/valuation/` | Bộ dữ liệu mẫu và bộ tính định giá bằng Python |
| `docs/`, `assets/minh-hoa/` | Tài liệu mô tả chức năng, phân công nhóm và hình minh họa |
| `legacy/streamlit/` | Giao diện Streamlit của phiên bản thử nghiệm trước |

[Tổng quan chức năng](docs/tong-quan-chuc-nang-ung-dung.md) · [Đặc tả chức năng & Use Case](docs/dac-ta-chuc-nang-va-use-case.md) · [Phân chia công việc](docs/phan-chia-cong-viec.md) · [Công nghệ và tổ chức hệ thống](docs/cong-nghe-va-to-chuc-he-thong.md)
