# Checklist công việc của Nguyễn Minh — Blockchain-R

Phạm vi phụ trách: **Trọng số ngành, Phân loại `Spread`, Cảnh báo thiếu `NVT` và Danh sách theo dõi** (thuộc 4 chức năng hiện tại của ứng dụng).

## 1. Thống nhất khung chung và JSON

- [x] Nắm vững bố cục chung (`shell`, thanh bên chọn token, tìm kiếm, điều hướng 5 trang) trong [quy ước khung giao diện và JSON](quy-uoc-khung-giao-dien-va-json.md).
- [x] Đối chiếu các trường JSON nhận từ `/api/tokens/{symbol}`: `weights`, `spread`, `fair` và `models["NVT"]`.

## 2. Xử lý logic & nghiệp vụ Blockchain

- [x] Kiểm tra ma trận trọng số 4 lĩnh vực blockchain (`DEX`, `Lending`, `Layer 1`, `Oracle / Infra`) trong `WEIGHTS` đảm bảo mỗi ngành cộng đúng `100%`:
  - `DEX`: `35% / 25% / 40%`
  - `Lending`: `35% / 20% / 45%`
  - `Layer 1`: `20% / 60% / 20%`
  - `Oracle / Infra`: `40% / 40% / 20%`
- [x] Kiểm tra logic phân loại 4 ngưỡng `Spread` trong `frontend/src/main.jsx`:
  - `< -20%`: *Thấp hơn vùng giá ước tính*
  - `-20%` đến `+20%` (gồm hai đầu mút): *Trong vùng giá ước tính*
  - `> +20%` đến `+50%` (gồm `+50%`): *Cao hơn vùng giá ước tính*
  - `> +50%`: *Cao hơn nhiều so với vùng ước tính*
- [x] Kiểm tra điều kiện thiếu dữ liệu on-chain (`fair == null` hoặc `spread == null`): trả về `—` kèm ghi chú *Chưa đủ dữ liệu*.
- [x] Kiểm tra cơ chế lưu/đọc *Danh sách theo dõi* qua `localStorage` khóa `"br-watch"`.

## 3. Nội dung hiển thị trên web

- [x] Kiểm tra trang/tab **So sánh ngành** (`sectors`): hiển thị đúng 4 cột `Lĩnh vực | So sánh ngành | NVT | DCF` và đủ 4 ngành.
- [x] Kiểm tra thông báo thiếu `NVT` khi mở `LINK`: hiển thị rõ *Thiếu khối lượng on-chain để tính NVT. Giá hợp lý và Spread chưa có.*
- [x] Kiểm tra nút *Theo dõi* / *Đang theo dõi* và trang **Danh sách theo dõi** (`watch`): liệt kê đúng các token đã đánh dấu, bấm vào chuyển về trang *Tổng quan* của token đó.

## 4. Ghép nối và kiểm thử chéo

- [x] Chạy ứng dụng qua `docker compose up --build -d --wait` và mở `http://localhost:8501`.
- [x] Kiểm tra chéo trên 4 token (`UNI`, `AAVE`, `ETH`, `LINK`):
  - `UNI`, `AAVE`, `ETH`: có đủ trọng số ngành, giá hợp lý, `Spread` và nhãn phân loại đúng ngưỡng.
  - `LINK`: cảnh báo thiếu `NVT`, `Spread` hiển thị `—`, vẫn giữ `So sánh ngành` và `DCF`.
- [x] Thử theo dõi token, tải lại trang (`F5`) và kiểm tra hiển thị trên màn hình hẹp.

## Kết quả nghiệm thu ngày 06/12/2026

Đã dựng ứng dụng bằng Docker Compose và kiểm tra API cùng giao diện Chromium tại `http://localhost:8501`. Với ba token đủ dữ liệu, giá hợp lý và Spread tính độc lập từ đầu vào khớp với API trước khi làm tròn và với số trên giao diện sau khi làm tròn.

| Token | Giá hợp lý (USD) | Spread | Nhãn quan sát | Kết quả |
|---|---:|---:|---|---|
| UNI | 11,72 | +21,6% | Cao hơn vùng giá ước tính | Đạt |
| AAVE | 178,37 | +3,9% | Trong vùng giá ước tính | Đạt |
| ETH | 2.310,27 | +42,0% | Cao hơn vùng giá ước tính | Đạt |
| LINK | — | — | Chưa đủ dữ liệu | Đạt. NVT thiếu đầu vào, hai mô hình còn lại vẫn hiển thị |

- Cả trang So sánh ngành và tab Trọng số ngành hiển thị đúng bốn cột, bốn ngành và từng tỷ lệ đã quy định. Tổng mỗi hàng bằng 100%.
- Đã dùng phản hồi API giả lập trong trình duyệt để thử −20,01%, −20%, 0%, +20%, +20,01%, +50% và +50,01%. Nhãn khớp cả bốn vùng, kể cả tại các đầu mút. Với hai trường hợp chỉ thiếu giá hợp lý hoặc chỉ thiếu Spread, thẻ chênh lệch hiển thị “—” và “Chưa đủ dữ liệu”.
- Trên màn hình 390 × 844, đã thêm UNI, tải lại trang, thêm LINK và mở danh sách có cả hai token. Chọn LINK từ danh sách đưa về đúng trang Tổng quan của LINK. Sau khi bỏ theo dõi LINK, khóa `br-watch` chỉ còn UNI.
- Ví dụ JSON trong tài liệu quy ước đã được cập nhật theo API hiện hành để phản ánh mức phạt pha loãng của UNI.

## Cập nhật hoàn thiện ngày 16/12/2026 (sau khi tích hợp dữ liệu trực tiếp)

- [x] Bổ sung bộ kiểm thử tự động [tests/test_sectors_spread_and_watchlist.py](../tests/test_sectors_spread_and_watchlist.py) (chạy `python3 -m unittest discover -s tests -p "test_sectors_spread_and_watchlist.py" -v` đạt **10/10** test; chạy cùng bộ test của Linh và Lương đạt **30/30** test).
- [x] Hoàn thiện chương báo cáo kỹ thuật [trong-so-nganh-spread-va-theo-doi.md](report/chapters/trong-so-nganh-spread-va-theo-doi.md) theo quy chuẩn `AGENTS.md`.
- [x] Kiểm tra build giao diện (`npm run build` trong `frontend/` thành công) và nghiệm thu lại trên Docker Compose tại `http://localhost:8501` với dữ liệu thị trường trực tiếp:
  - Trang **So sánh ngành** hiển thị đủ 4 hàng ngành (`DEX`, `Lending`, `Layer 1`, `Oracle / Infra`) với đúng 4 cột trọng số.
  - Với `UNI` (dữ liệu trực tiếp): thị giá `3,92 USD`, giá hợp lý `5,12 USD`, `Spread = -23,5%` hiển thị đúng nhãn *Thấp hơn vùng giá ước tính*.
  - Với `LINK` (dữ liệu trực tiếp): thị giá `7,09 USD`, thẻ *Giá hợp lý* và *Chênh lệch giá* hiển thị `—` kèm *Chưa đủ dữ liệu*, bật cảnh báo *Thiếu khối lượng on-chain để tính NVT. Giá hợp lý và Spread chưa có.*, hai mô hình *So sánh ngành* (`1,18` tỷ USD) và *DCF* (`0,34` tỷ USD) vẫn hiển thị bình thường.
  - Luồng **Theo dõi** (`LINK` → `Đang theo dõi` → tải lại trang → mở *Danh sách theo dõi* → bấm `Chainlink · LINK` quay lại *Tổng quan* → bỏ theo dõi) hoạt động chính xác.
