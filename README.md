# Blockchain-R

Dashboard định giá token bằng React, shadcn/ui và FastAPI. Bản demo dùng dữ liệu minh họa cho UNI, AAVE, ETH và LINK. Chuỗi giá 90 ngày là dữ liệu mô phỏng. Đường tham chiếu thể hiện giá hợp lý ở kỳ định giá hiện tại.

## Chạy với Docker

Từ thư mục gốc có Docker Compose, chạy:

```bash
docker compose up --build -d --wait
```

Mở [dashboard](http://localhost:8501) hoặc [tài liệu API](http://localhost:8501/api/docs). Đổi cổng bằng `APP_PORT=8502 docker compose up --build -d --wait`. Dùng `docker compose logs -f web` để xem nhật ký và `docker compose down` để dừng. Chạy lại với `--build` sau khi sửa mã nguồn.

## Cấu trúc

| Vị trí | Nội dung |
|---|---|
| `frontend/` | Giao diện React, các thành phần shadcn/ui, biểu đồ Recharts và cấu hình Vite |
| `app/api.py` | FastAPI phục vụ JSON và bản build giao diện |
| `app/data/`, `app/valuation/` | Bộ dữ liệu mẫu và phép tính định giá Python |
| `docs/`, `assets/minh-hoa/` | Tài liệu dự án, phân công và hình minh họa |
| `legacy/streamlit/` | Giao diện Streamlit của phiên bản trước |

[Phân chia công việc](docs/phan-chia-cong-viec.md) · [Công nghệ và tổ chức hệ thống](docs/cong-nghe-va-to-chuc-he-thong.md)
