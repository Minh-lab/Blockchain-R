# Quy ước khung giao diện chung và hợp đồng JSON

Tài liệu này là quy tắc thống nhất cho cả nhóm **Blockchain-R** khi phát triển độc lập từng phần nội dung bên trong và ghép nối vào hệ thống chung. Mọi thay đổi liên quan đến khung bố cục hoặc cấu trúc phản hồi của `/api/tokens/{symbol}` phải tuân thủ quy ước dưới đây.

## 1. Quy ước khung giao diện chung (`frontend/`)

### Bố cục tổng thể (`shell`)
- **Thanh bên (`aside`):** Chứa logo `Blockchain-R`, nút mở hộp thoại *Tìm token*, danh sách năm trang điều hướng và danh sách nhanh bốn token (`UNI`, `AAVE`, `ETH`, `LINK`). Trên màn hình hẹp (`<= 760 px`), thanh bên tự thu gọn và mở dạng lớp phủ (`scrim`).
- **Thanh đầu trang (`header`):** Có nút bật/tắt thanh bên, tiêu đề *Phân tích tài sản* và nhãn *Dữ liệu minh họa*.
- **Vùng tiêu đề token (`heading`):** Hiển thị tên trang hiện tại, nút chọn nhanh token (kèm biểu tượng `/tokens/<symbol>.svg`), mạng/nhóm ngành và nút *Theo dõi* (`localStorage` khóa `br-watch`).
- **Hộp thoại chọn token (`dialog`):** Tìm kiếm không phân biệt hoa thường theo `name` hoặc `symbol`; nhấn `Escape` hoặc bấm ra ngoài để đóng.

### Định danh năm trang điều hướng

| Mã trang (`page`) | Nhãn hiển thị | Nguồn dữ liệu chính | Phụ trách nội dung |
|---|---|---|---|
| `overview` | Tổng quan | Tất cả trường của `/api/tokens/{symbol}` | Nguyễn Thị Cẩm Ly |
| `models` | Mô hình định giá | `models`, `weights`, `sector` | Trần Ngọc Lương |
| `inputs` | Dữ liệu đầu vào | `supply`, `revenue`, `volume`, `tvl`, `fdv`, `total`, `adjusted` | Mã Khánh Linh |
| `sectors` | So sánh ngành | `weights` | Nguyễn Minh |
| `watch` | Danh sách theo dõi | `tokens` + `localStorage("br-watch")` | Nguyễn Minh |

### Quy chuẩn hiển thị số liệu và trạng thái
- **Định dạng số:** Dùng chuẩn `vi-VN` (dấu phẩy thập phân `,`, phân cách hàng nghìn `.`). Mặc định 2 chữ số thập phân; số nguyên như cung lưu hành, doanh thu, giao dịch on-chain hiển thị 0 chữ số thập phân; `Spread` và `Hệ số pha loãng` hiển thị 1 chữ số thập phân kèm `%`.
- **Giá trị tiền tệ:** Luôn gắn đơn vị `USD` cho giá (`14,25 USD`) và `tỷ USD` hoặc `triệu USD` đúng theo cột đơn vị trong bảng.
- **Dữ liệu thiếu (`null`):**
  - Trên thẻ chỉ số (`metrics`): hiển thị ký tự `—`.
  - Trong bảng chi tiết (`Details`): hiển thị chuỗi `Thiếu dữ liệu`.
  - Khi `fair == null`: hiển thị khối thông báo trạng thái nêu rõ nguyên nhân thiếu dữ liệu đầu vào (`NVT`), không tự suy diễn giá gộp hay `Spread`.
- **Ba trạng thái bắt buộc của màn hình:** Đang tải (`Đang tải dữ liệu…`), Lỗi kết nối (kèm nút `Thử lại`) và Có dữ liệu.

---

## 2. Quy ước hợp đồng JSON của API (`app/api.py`)

### Danh sách endpoint thống nhất
- `GET /api/health` → trả về `{"status": "ok"}`.
- `GET /api/tokens` → trả về mảng danh mục `[{"symbol": "UNI", "name": "Uniswap", "sector": "DEX"}, ...]`.
- `GET /api/tokens/{symbol}` → không phân biệt hoa thường ở `{symbol}`. Nếu mã không tồn tại, trả về HTTP `404` với `{"detail": "Không tìm thấy token"}`.

### Cấu trúc JSON chuẩn của `GET /api/tokens/{symbol}`

```json
{
  "name": "Uniswap",
  "sector": "DEX",
  "price": 14.25,
  "supply": 620,
  "fdv": 14.25,
  "volume": 157,
  "revenue": 560,
  "ps": 19,
  "tvl": 4.7,
  "symbol": "UNI",
  "models": {
    "So sánh ngành": 10.64,
    "NVT": 9.42,
    "DCF": 3.3929411764705883
  },
  "total": 7.436176470588235,
  "penalty": 0.022580645161290304,
  "adjusted": 7.268262808349146,
  "fair": 11.723004529595396,
  "spread": 21.555868753825514,
  "weights": {
    "DEX": [0.35, 0.25, 0.4],
    "Lending": [0.35, 0.2, 0.45],
    "Layer 1": [0.2, 0.6, 0.2],
    "Oracle / Infra": [0.4, 0.4, 0.2]
  },
  "history": [
    { "date": "2026-09-06", "price": 12.1 }
  ],
  "demo": true
}
```

### Quy tắc từng nhóm trường trong JSON

| Nhóm trường | Tên trường | Kiểu dữ liệu | Đơn vị / Quy ước bắt buộc |
|---|---|---|---|
| Định danh | `symbol`, `name`, `sector` | `string` | `symbol` viết hoa (`UNI`); `sector` thuộc 4 nhóm trong `weights` |
| Dữ liệu đầu vào | `price` | `number` | Giá thị trường (`USD`) |
| | `supply`, `revenue` | `number` | `triệu token` và `triệu USD/năm` |
| | `fdv`, `tvl` | `number` / `number \| null` | `tỷ USD` (`tvl` có thể là `null`) |
| | `volume` | `number \| null` | `triệu USD/ngày`; nếu thiếu phải trả `null`, không dùng `0` |
| | `ps` | `number` | Hệ số P/S trung vị ngành |
| Kết quả định giá | `models` | `object` | Đủ 3 khóa: `"So sánh ngành"`, `"NVT"`, `"DCF"` (đơn vị `tỷ USD`, hoặc `null` nếu thiếu đầu vào) |
| | `penalty` | `number` | Hệ số phạt pha loãng dạng thập phân từ `0` đến `0.40` (tương ứng `0%`–`40%`) |
| | `total`, `adjusted` | `number \| null` | Vốn hóa gộp trước và sau pha loãng (`tỷ USD`) |
| | `fair`, `spread` | `number \| null` | `fair` tính bằng `USD`; `spread` tính bằng `%` (ví dụ `18.81` cho `+18,8%`) |
| Tham chiếu & biểu đồ | `weights` | `object` | Mỗi ngành là mảng 3 số theo đúng thứ tự `[So sánh ngành, NVT, DCF]`, tổng bằng `1.0` |
| | `history` | `array` | Danh sách 90 phần tử `{"date": "YYYY-MM-DD", "price": number}` tăng dần theo ngày |
| | `demo` | `boolean` | `true` khi dùng dữ liệu minh họa |

### Quy tắc xử lý trường thiếu (`null`)
1. Không tự động thay `null` bằng `0` cho `volume` hoặc `tvl`.
2. Khi bất kỳ giá trị nào trong `models` là `null` (như `LINK` thiếu `volume` nên `"NVT": null`), máy chủ **bắt buộc** trả về `"total": null`, `"adjusted": null`, `"fair": null`, `"spread": null` và vẫn giữ nguyên giá trị của các mô hình còn tính được (`"So sánh ngành"`, `"DCF"`).
3. Không đổi tên khóa JSON khi chưa có sự thống nhất của cả bốn thành viên.

---

[Phân chia công việc](phan-chia-cong-viec.md) · [Công nghệ và tổ chức hệ thống](cong-nghe-va-to-chuc-he-thong.md)
