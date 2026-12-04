# Công nghệ và cách tổ chức hệ thống Blockchain-R

| Thành phần | Công nghệ | Nhiệm vụ |
|---|---|---|
| Giao diện | React, shadcn/ui, Tailwind CSS | Tra cứu token, quản lý trạng thái giao diện, trình bày chỉ số và bảng dữ liệu |
| Biểu đồ | Recharts | Hiển thị chuỗi giá mô phỏng và đường tham chiếu giá hợp lý hiện tại |
| Máy chủ | Python, FastAPI, Uvicorn | Trả danh mục token và kết quả định giá qua HTTP dưới dạng JSON |
| Dữ liệu | Bộ dữ liệu minh họa trong Python | Cung cấp dữ liệu nhất quán cho bốn token. CoinGecko và DeFiLlama là các nguồn dự kiến cho giai đoạn kết nối dữ liệu thực |
| Chạy ứng dụng | Vite, Docker, Docker Compose | Vite biên dịch giao diện. FastAPI phục vụ giao diện và API trong cùng container |
| Mã nguồn | Git và GitHub | Quản lý phiên bản và phối hợp giữa các thành viên |

Khi người dùng chọn UNI, React gửi yêu cầu lấy dữ liệu theo mã token. FastAPI gọi mô-đun định giá để tính ba mô hình, áp dụng trọng số ngành và hệ số pha loãng rồi trả JSON. React hiển thị giá và các kết quả thành phần. Với LINK, khối lượng on-chain còn thiếu nên phần NVT, giá gộp và Spread để trống. Danh sách theo dõi được lưu trên trình duyệt người dùng.

[Phân chia công việc](phan-chia-cong-viec.md)
