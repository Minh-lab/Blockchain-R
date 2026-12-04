# Checklist công việc của Nguyễn Minh — Blockchain-R

Phạm vi phụ trách: **Trọng số ngành, Phân loại `Spread`, Cảnh báo thiếu `NVT` và Danh sách theo dõi** (thuộc 4 chức năng hiện tại của ứng dụng).

## 1. Thống nhất khung chung và JSON

- [ ] Nắm vững bố cục chung (`shell`, thanh bên chọn token, tìm kiếm, điều hướng 5 trang) trong [quy ước khung giao diện và JSON](quy-uoc-khung-giao-dien-va-json.md).
- [ ] Đối chiếu các trường JSON nhận từ `/api/tokens/{symbol}`: `weights`, `spread`, `fair` và `models["NVT"]`.

## 2. Xử lý logic & nghiệp vụ Blockchain

- [ ] Kiểm tra ma trận trọng số 4 lĩnh vực blockchain (`DEX`, `Lending`, `Layer 1`, `Oracle / Infra`) trong `WEIGHTS` đảm bảo mỗi ngành cộng đúng `100%`:
  - `DEX`: `35% / 25% / 40%`
  - `Lending`: `35% / 20% / 45%`
  - `Layer 1`: `20% / 60% / 20%`
  - `Oracle / Infra`: `40% / 40% / 20%`
- [ ] Kiểm tra logic phân loại 4 ngưỡng `Spread` trong `frontend/src/main.jsx`:
  - `< -20%`: *Thấp hơn vùng giá ước tính*
  - `-20%` đến `+20%` (gồm hai đầu mút): *Trong vùng giá ước tính*
  - `> +20%` đến `+50%` (gồm `+50%`): *Cao hơn vùng giá ước tính*
  - `> +50%`: *Cao hơn nhiều so với vùng ước tính*
- [ ] Kiểm tra điều kiện thiếu dữ liệu on-chain (`fair == null` hoặc `spread == null`): trả về `—` kèm ghi chú *Chưa đủ dữ liệu*.
- [ ] Kiểm tra cơ chế lưu/đọc *Danh sách theo dõi* qua `localStorage` khóa `"br-watch"`.

## 3. Nội dung hiển thị trên web

- [ ] Kiểm tra trang/tab **So sánh ngành** (`sectors`): hiển thị đúng 4 cột `Lĩnh vực | So sánh ngành | NVT | DCF` và đủ 4 ngành.
- [ ] Kiểm tra thông báo thiếu `NVT` khi mở `LINK`: hiển thị rõ *Thiếu khối lượng on-chain để tính NVT. Giá hợp lý và Spread chưa có.*
- [ ] Kiểm tra nút *Theo dõi* / *Đang theo dõi* và trang **Danh sách theo dõi** (`watch`): liệt kê đúng các token đã đánh dấu, bấm vào chuyển về trang *Tổng quan* của token đó.

## 4. Ghép nối và kiểm thử chéo

- [ ] Chạy ứng dụng qua `docker compose up --build -d --wait` và mở `http://localhost:8501`.
- [ ] Kiểm tra chéo trên 4 token (`UNI`, `AAVE`, `ETH`, `LINK`):
  - `UNI`, `AAVE`, `ETH`: có đủ trọng số ngành, giá hợp lý, `Spread` và nhãn phân loại đúng ngưỡng.
  - `LINK`: cảnh báo thiếu `NVT`, `Spread` hiển thị `—`, vẫn giữ `So sánh ngành` và `DCF`.
- [ ] Thử theo dõi token, tải lại trang (`F5`) và kiểm tra hiển thị trên màn hình hẹp.
