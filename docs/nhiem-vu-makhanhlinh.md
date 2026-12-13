# Nhiệm vụ thực hiện — Mã Khánh Linh (Blockchain-R)

Tài liệu này tổng hợp phạm vi công việc, đầu việc chi tiết, tiêu chí kiểm thử và kết quả triển khai của **Mã Khánh Linh** trong dự án **Blockchain-R**, bám sát [phân chia công việc](phan-chia-cong-viec.md), [quy ước khung giao diện và JSON](quy-uoc-khung-giao-dien-va-json.md) và [đặc tả chức năng & Use Case](dac-ta-chuc-nang-va-use-case.md).

## 1. Phạm vi phụ trách

- **Mảng chức năng chính:** **Dữ liệu token (on-chain, giao thức DeFi), API FastAPI và bảng Dữ liệu đầu vào**.
- **Vị trí trong kiến trúc hệ thống:** Lớp dữ liệu (**Data Layer**) và cổng giao tiếp API giữa backend Python với giao diện React.
- **Nhóm chức năng & Use Case tương ứng:** **F02** (Thu thập và chuẩn hóa dữ liệu), một phần **F06** (Xử lý trường `null` khi thiếu dữ liệu) và **UC02** (Thu thập dữ liệu).
- **Các tệp mã nguồn liên quan trực tiếp:**
  - `app/data/demo.py` — Cấu trúc `Token` và bộ dữ liệu chuẩn hóa dự phòng của 4 token.
  - `app/data/cache.py` — Bộ đệm tệp cục bộ theo TTL (`1.800 giây`) hạn chế lỗi `HTTP 429`.
  - `app/data/provider.py` — Bộ thu thập dữ liệu thị trường từ CoinGecko API v3 và DeFiLlama API kèm cơ chế dự phòng (`stale_cache` / `demo`).
  - `app/api.py` — Máy chủ FastAPI cung cấp các endpoint JSON và phục vụ giao diện tĩnh.
  - `frontend/src/main.jsx` — Phần hiển thị trang và tab **Dữ liệu đầu vào** (`inputs`) kèm nguồn dữ liệu, thời điểm cập nhật và nút làm mới.
  - `tests/test_data_and_api.py` — Bộ kiểm thử tự động cho bộ đệm, lớp dữ liệu và hợp đồng JSON của API.

---

## 2. Chi tiết các đầu việc cần thực hiện

### 2.1. Chuẩn hóa dữ liệu token và giao thức (`app/data/demo.py`)

Xây dựng và kiểm soát tính nhất quán của tập dữ liệu đầu vào cho 4 token đại diện 4 nhóm ngành blockchain. Mọi chỉ số phải thống nhất đơn vị trước khi chuyển sang bộ định giá (`app/valuation/engine.py`):

| Token | Tên dự án | Lĩnh vực (`sector`) | Giá (`USD`) | Cung lưu hành (`triệu`) | FDV (`tỷ USD`) | Giao dịch on-chain/ngày (`triệu USD`) | Doanh thu năm (`triệu USD`) | P/S ngành | TVL (`tỷ USD`) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `UNI` | Uniswap | DEX | 14,25 | 620 | 14,25 | 157 | 560 | 19 | 4,7 |
| `AAVE` | Aave | Lending | 185,40 | 15 | 2,9664 | 65 | 210 | 18 | 12,8 |
| `ETH` | Ethereum | Layer 1 | 3.280,00 | 120 | 393,60 | 6.700 | 6.200 | 23 | 52,6 |
| `LINK` | Chainlink | Oracle / Infra | 16,90 | 650 | 16,90 | `None` (thiếu) | 390 | 21 | `None` (thiếu) |

**Quy tắc bắt buộc:**
- Giữ nguyên giá trị `None` (trả ra JSON là `null`) cho các trường chưa có dữ liệu (`volume`, `tvl` của `LINK`); **không** thay thế bằng `0` vì sẽ làm sai lệch mô hình NVT.
- Phân biệt rõ **khối lượng giao dịch on-chain** (dùng cho mô hình NVT) với khối lượng giao dịch trên sàn tập trung (CEX).
- Tên `sector` của từng token phải khớp chính xác với khóa trong ma trận trọng số `WEIGHTS` (`DEX`, `Lending`, `Layer 1`, `Oracle / Infra`).

### 2.2. Xây dựng và duy trì API FastAPI (`app/api.py`)

Đảm bảo máy chủ API đáp ứng đúng hợp đồng JSON chung của cả nhóm:

1. **`GET /api/health`**
   - Trả về HTTP `200` với nội dung `{"status": "ok"}`.
   - Phục vụ kiểm tra trạng thái sống (`HEALTHCHECK`) của container Docker.
2. **`GET /api/tokens`**
   - Trả về danh sách danh mục token dạng mảng `[{"symbol": "UNI", "name": "Uniswap", "sector": "DEX"}, ...]`.
3. **`GET /api/tokens/{symbol}`**
   - Chuẩn hóa `{symbol}` không phân biệt chữ hoa/thường (`symbol.upper()`).
   - Nếu mã không tồn tại, trả về HTTP `404` kèm `{"detail": "Không tìm thấy token"}`.
   - Khi mã hợp lệ, gọi `evaluate(token)` và trả đầy đủ các trường theo hợp đồng JSON:
     - Định danh: `symbol`, `name`, `sector`.
     - Đầu vào: `price`, `supply`, `fdv`, `volume`, `revenue`, `ps`, `tvl`.
     - Kết quả định giá: `models`, `total`, `penalty`, `adjusted`, `fair`, `spread`.
     - Tham chiếu & biểu đồ: `weights`, `history` (90 điểm ngày), `demo`.
   - Với `LINK` (thiếu `volume`), đảm bảo JSON giữ nguyên giá trị của `"So sánh ngành"` và `"DCF"`, đồng thời trả `null` cho `"NVT"`, `total`, `adjusted`, `fair`, `spread`.
4. **Phục vụ giao diện & tài liệu API:**
   - Tự động gắn (mount) thư mục `static` chứa bản build React tại `/` và cung cấp Swagger UI tại `/api/docs`.
   - Không tự ý đổi tên khóa JSON khi chưa thống nhất với ba thành viên còn lại.

### 2.3. Hiển thị bảng Dữ liệu đầu vào trên web (`frontend/src/main.jsx`)

Phụ trách nội dung của trang điều hướng **Dữ liệu đầu vào** (`page === "inputs"`) và tab **Dữ liệu đầu vào** (`tab === "inputs"`) trên màn hình *Tổng quan*:

- Hiển thị đầy đủ 7 chỉ số với cấu trúc 3 cột `Chỉ số | Giá trị | Đơn vị`:
  1. Cung lưu hành (`triệu <SYMBOL>`, 0 chữ số thập phân)
  2. Doanh thu giao thức mỗi năm (`triệu USD`, 0 chữ số thập phân)
  3. Giao dịch on-chain mỗi ngày (`triệu USD`, 0 chữ số thập phân)
  4. Tổng giá trị khóa (`tỷ USD`, 2 chữ số thập phân)
  5. FDV (`tỷ USD`, 2 chữ số thập phân)
  6. Vốn hóa trước điều chỉnh (`tỷ USD`, 2 chữ số thập phân)
  7. Vốn hóa sau điều chỉnh (`tỷ USD`, 2 chữ số thập phân)
- Định dạng số theo chuẩn `vi-VN` (dấu phẩy `,` cho phần thập phân, dấu chấm `.` phân cách hàng nghìn).
- Xử lý hiển thị trường `null`:
  - `volume == null` hoặc `tvl == null`: hiển thị chuỗi **`Thiếu dữ liệu`**.
  - `total == null` hoặc `adjusted == null`: hiển thị ký tự **`—`**.

---

## 3. Phối hợp đầu vào – đầu ra với các thành viên khác

| Thành viên | Mảng phụ trách | Điểm ghép nối với Mã Khánh Linh |
|---|---|---|
| **Nguyễn Thị Cẩm Ly** | 3 mô hình định giá & Giá hợp lý | Nhận đối tượng `Token` từ `app/data/demo.py` làm đầu vào cho hàm `evaluate()` trong `app/valuation/engine.py`. |
| **Nguyễn Minh** | Trọng số ngành, `Spread` & Theo dõi | Nhận `weights`, `spread`, `fair`, `models["NVT"]` từ `/api/tokens/{symbol}` để phân loại ngưỡng và bật cảnh báo thiếu `NVT`. |
| **Trần Ngọc Lương** | Tổng quan giá, Pha loãng & Biểu đồ | Nhận `price`, `fair`, `spread`, `penalty`, `history` từ `/api/tokens/{symbol}` để hiển thị 4 thẻ chỉ số và biểu đồ giá 7/30/90 ngày. |

---

## 4. Checklist thực hiện và kiểm thử

### Kiểm tra mã nguồn & hợp đồng JSON
- [ ] Đối chiếu toàn bộ trường dữ liệu và đơn vị trong `app/data/demo.py` với [quy ước JSON](quy-uoc-khung-giao-dien-va-json.md).
- [ ] Kiểm tra 3 endpoint `/api/health`, `/api/tokens`, `/api/tokens/{symbol}` trong `app/api.py`.
- [ ] Kiểm tra bảng *Dữ liệu đầu vào* (`inputs`) trong `frontend/src/main.jsx` hiển thị đúng đủ 7 dòng và định dạng `vi-VN`.

### Kiểm thử chạy thực tế qua Docker
Khởi chạy dự án từ thư mục `Blockchain-R`:

```powershell
docker compose up --build -d --wait
```

Sau khi container đạt trạng thái `healthy`, kiểm tra lần lượt các kịch bản sau:
- [ ] Mở `http://localhost:8501/api/health` → trả về `{"status": "ok"}`.
- [ ] Mở `http://localhost:8501/api/docs` → thấy đầy đủ 3 endpoint và chạy thử được trên Swagger UI.
- [ ] Gọi `GET /api/tokens` → trả đủ 4 token `UNI`, `AAVE`, `ETH`, `LINK`.
- [ ] Gọi `GET /api/tokens/uni` (chữ thường) → vẫn trả HTTP `200` với `"symbol": "UNI"`.
- [ ] Gọi `GET /api/tokens/XYZ` (mã không tồn tại) → trả HTTP `404` với `{"detail": "Không tìm thấy token"}`.
- [ ] Gọi `GET /api/tokens/LINK` → `volume`, `tvl`, `models["NVT"]`, `total`, `adjusted`, `fair`, `spread` đều là `null`, còn `"So sánh ngành"` và `"DCF"` vẫn có số liệu hợp lệ.
- [ ] Trên giao diện `http://localhost:8501`: chọn từng token (`UNI`, `AAVE`, `ETH`, `LINK`), mở trang/tab **Dữ liệu đầu vào** để xác nhận số liệu, đơn vị và chuỗi `Thiếu dữ liệu` (với `LINK`) hiển thị chính xác.

---

## 5. Hướng mở rộng giai đoạn tiếp theo (dự kiến)

Khi nâng cấp từ bản demo dữ liệu tĩnh sang dữ liệu thị trường thời gian thực (theo thiết kế **UC02** và tài liệu kỹ thuật nội bộ), mảng **Data Layer** của Mã Khánh Linh dự kiến bổ sung:

1. **Kết nối nguồn dữ liệu thực:**
   - **CoinGecko API v3:** Lấy thông tin nhận dạng, thị giá, vốn hóa thị trường, cung lưu hành, FDV và chuỗi lịch sử giá 90 ngày.
   - **DeFiLlama API:** Lấy TVL, phí và doanh thu giao thức quy đổi theo năm.
2. **Cơ chế bộ đệm (Local File Cache):**
   - Lưu đệm dữ liệu theo mã tài sản với thời gian sống **TTL = 1.800 giây** (30 phút) để hạn chế lỗi giới hạn truy vấn (`HTTP 429 Rate Limit`).
3. **Quản lý trạng thái dữ liệu & dự phòng lỗi (Fallback):**
   - Ghi nhận nguồn, kỳ đo và thời điểm cập nhật của từng chỉ số.
   - Khi API ngoài gián đoạn, sử dụng bản đệm gần nhất kèm thông báo trạng thái dữ liệu cũ hoặc quay về dữ liệu mẫu an toàn, giữ nguyên quy tắc trả `null` cho các trường không lấy được.

---

[Phân chia công việc](phan-chia-cong-viec.md) · [Quy ước khung giao diện và JSON](quy-uoc-khung-giao-dien-va-json.md) · [Đặc tả Use Case](dac-ta-use-case.md)
