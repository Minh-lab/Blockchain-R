# Nhiệm vụ thực hiện — Nguyễn Thị Cẩm Ly (Blockchain-R)

Tài liệu này tổng hợp phạm vi công việc, đặc tả kỹ thuật, rà soát mã nguồn hiện tại và checklist nghiệm thu của **Nguyễn Thị Cẩm Ly** trong dự án **Blockchain-R**, bám sát [bảng phân chia công việc](phan-chia-cong-viec.md), [quy ước khung giao diện và JSON](quy-uoc-khung-giao-dien-va-json.md) và [đặc tả chức năng & Use Case](dac-ta-chuc-nang-va-use-case.md).

## 1. Phạm vi phụ trách

- **Mảng chức năng chính:** **Tổng quan giá & Pha loãng** (trang `overview` — *Tổng quan* gồm 4 thẻ chỉ số chính, xử lý tỷ lệ `FDV / Vốn hóa thị trường`, mức phạt pha loãng và biểu đồ giá 7 / 30 / 90 ngày).
- **Vị trí trong kiến trúc hệ thống:** Nhánh xử lý rủi ro pha loãng trong lớp định giá (`Valuation Engine`), nhánh tạo chuỗi lịch sử giá 90 ngày trong lớp dữ liệu (`Data Layer`) và màn hình tổng quan chính trong lớp giao diện (`Frontend`).
- **Nhóm chức năng & Use Case tương ứng:** Phần điều chỉnh pha loãng của **F03** (Định giá theo ba mô hình và điều chỉnh pha loãng), phần thẻ chỉ số & biểu đồ của **F05** (Hiển thị trực quan và theo dõi), phần hiển thị `null` trên trang tổng quan của **F06**, cùng **UC03** và **UC05**.
- **Các tệp mã nguồn, kiểm thử & báo cáo liên quan trực tiếp:**
  - `app/data/provider.py` — Hàm `illustrative_history` và chuẩn hóa mảng `history` 90 ngày trong `MarketDataProvider`.
  - `app/valuation/engine.py` — Phần tính tỷ lệ `FDV / Market Cap` và hệ số phạt pha loãng `penalty` trong `evaluate`.
  - `frontend/src/main.jsx` — Thành phần `History` (biểu đồ Recharts 7 / 30 / 90 ngày + `ReferenceLine`), khối `metrics` (4 thẻ chỉ số) và phần hiển thị trang `overview`.
  - `tests/test_overview_and_dilution.py` — Bộ kiểm thử tự động bằng `pytest` cho chuỗi lịch sử giá 90 ngày, công thức phạt pha loãng và hợp đồng API cho 4 token.
  - [report/chapters/tong-quan-gia-va-pha-loang.md](report/chapters/tong-quan-gia-va-pha-loang.md) — Chương báo cáo kỹ thuật phần *Tổng quan giá và pha loãng* soạn theo quy chuẩn `AGENTS.md`.

---

## 2. Đặc tả kỹ thuật chi tiết

### 2.1. Backend — Chuỗi lịch sử giá 90 ngày (`app/data/provider.py`)

- **Chế độ minh họa (`illustrative_history(symbol, price)`):**
  - Sinh cố định `90` điểm dữ liệu tăng dần theo ngày, kết thúc tại mốc `2026-12-04` (tức từ `2026-09-06` đến `2026-12-04`).
  - Dùng `random.Random(symbol)` kết hợp hàm sin để tạo dao động xác định (deterministic) theo từng `symbol`; điểm cuối cùng (`days_ago == 0`) bằng đúng `price` hiện tại, làm tròn `2` chữ số thập phân.
  - Cấu trúc mỗi phần tử: `{"date": "YYYY-MM-DD", "price": number}`.
- **Chế độ dữ liệu thực (`MarketDataProvider._normalize_market_chart` & `get_token_bundle`):**
  - Chuẩn hóa dữ liệu `/coins/{id}/market_chart` từ CoinGecko API v3 về một điểm mỗi ngày (UTC), sắp xếp tăng dần và cắt lấy tối đa `90` ngày gần nhất (`ordered[-90:]`).
  - Nếu dữ liệu thực có ít hơn `7` điểm, hệ thống tự động lùi về `illustrative_history(symbol, resolved_price)` để bảo đảm biểu đồ luôn có đủ chuỗi 90 ngày hợp lệ.

### 2.2. Backend — Tỷ lệ `FDV / Market Cap` và mức phạt pha loãng (`app/valuation/engine.py`)

- **Vốn hóa thị trường ước tính (tỷ USD):**
  - `market_cap = token.price * token.supply / 1000` (với `price` tính bằng `USD` và `supply` tính bằng `triệu token`).
- **Tỷ lệ pha loãng (`ratio`):**
  - `ratio = token.fdv / market_cap` (cả `fdv` và `market_cap` đều tính theo `tỷ USD`).
- **Công thức hệ số phạt pha loãng (`penalty`):**
  - `penalty = min(0.40, max(0, (ratio - 1.5) / 5))`
  - Không áp dụng phạt (`0.0`) khi `ratio <= 1.5`; tăng tuyến tính với độ dốc `0,2` mỗi `1,0` lần vượt ngưỡng trên khoảng `(1,5; 3,5)`; chặn trần tối đa ở `0.40` (tương ứng `40%`) khi `ratio >= 3.5`.
- **Áp dụng vào vốn hóa gộp (`adjusted`):**
  - Khi cả 3 mô hình đều hợp lệ, `adjusted = combined * (1 - penalty)` và `fair = adjusted * 1000 / token.supply`.
  - Khi thiếu mô hình (như `LINK` thiếu `NVT`), `penalty` vẫn được tính và trả về bình thường trong JSON, còn `total`, `adjusted`, `fair`, `spread` giữ giá trị `None` (`null`).

### 2.3. Frontend — Trang `overview` (`frontend/src/main.jsx`)

- **Bốn thẻ chỉ số chính (`metrics`):**
  1. **Giá thị trường:** Hiển thị `cash(data.price)` theo chuẩn `vi-VN` 2 chữ số thập phân kèm `USD`; chú thích phụ `"Giá mỗi " + symbol`.
  2. **Giá hợp lý:** Hiển thị `cash(data.fair)` (hiển thị `"—"` khi `data.fair == null`); chú thích phụ `"Sau điều chỉnh pha loãng"`.
  3. **Chênh lệch giá:** Hiển thị `data.spread` kèm dấu `+` nếu dương, 1 chữ số thập phân theo chuẩn `vi-VN` và ký hiệu `%` (hoặc `"—"` nếu `null`); chú thích phụ phân loại theo 4 ngưỡng hoặc `"Chưa đủ dữ liệu"`.
  4. **Hệ số pha loãng:** Hiển thị `fmt(data.penalty * 100, 1) + "%"` (1 chữ số thập phân); chú thích phụ `"FDV gấp " + fmt(data.fdv / ((data.price * data.supply) / 1000)) + " lần vốn hóa thị trường"`.
- **Khối cảnh báo thiếu dữ liệu (`overview`):**
  - Khi `data.fair == null`, hiển thị thẻ trạng thái `role="status"` (`className="notice"`): *"Thiếu khối lượng on-chain để tính NVT. Giá hợp lý và Spread chưa có."*
- **Biểu đồ giá (`History` dùng Recharts):**
  - Cắt lát dữ liệu theo khung chọn `7`, `30`, `90` ngày (`data.history.slice(-days)`), mặc định `30` ngày, nút chuyển trạng thái có `aria-pressed`.
  - Vẽ đường giá (`AreaChart` + `Area`) với trục hoành định dạng `DD/MM`, tooltip định dạng `DD/MM/YYYY` và giá trị tiền tệ `vi-VN`.
  - Khi `data.fair != null`, hiển thị chú giải *"Giá hợp lý hiện tại"* và vẽ đường tham chiếu nét đứt (`ReferenceLine` tại `y={data.fair}`); khi `data.fair == null`, ẩn cả chú giải lẫn `ReferenceLine`.

### 2.4. Hợp đồng JSON (`/api/tokens/{symbol}`)

Các trường từ `GET /api/tokens/{symbol}` mà mảng *Tổng quan giá & Pha loãng* trực tiếp sản xuất hoặc tiêu thụ:

| Trường JSON | Kiểu dữ liệu | Vai trò trong mảng của Ly |
|---|---|---|
| `symbol`, `name`, `sector` | `string` | Định danh token trên tiêu đề trang và biểu đồ |
| `price` | `number` | Tính `market_cap`, hiển thị thẻ *Giá thị trường* |
| `supply` | `number` | Tính `market_cap = price * supply / 1000` (triệu token) |
| `fdv` | `number` | Tính tỷ lệ `FDV / Market Cap` (tỷ USD) |
| `penalty` | `number` | Kết quả mức phạt pha loãng (`0` đến `0.40`), hiển thị thẻ *Hệ số pha loãng* |
| `fair` | `number \| null` | Hiển thị thẻ *Giá hợp lý* và đường `ReferenceLine` trên biểu đồ |
| `spread` | `number \| null` | Hiển thị thẻ *Chênh lệch giá* (`%`) và nhãn đánh giá |
| `history` | `array` | Mảng `{"date": "YYYY-MM-DD", "price": number}` cho biểu đồ 7 / 30 / 90 ngày |
| `sources` | `object` | `sources.history` quyết định nhãn phụ biểu đồ (*CoinGecko* hay *mô phỏng*) |

---

## 3. Rà soát mã nguồn hiện tại & Đề xuất sửa lỗi

Qua đối chiếu trực tiếp mã nguồn trong `app/valuation/engine.py`, `app/data/provider.py` và `frontend/src/main.jsx` với đặc tả và yêu cầu kiểm thử biên:

1. **Chưa chặn lỗi chia cho 0 khi `price <= 0` hoặc `supply <= 0` trong `app/valuation/engine.py`:**
   - **Hiện trạng (`app/valuation/engine.py`, dòng 16):** `ratio = token.fdv / (token.price * token.supply / 1000)`. Nếu `token.price == 0` hoặc `token.supply == 0`, hàm `evaluate` ném ngoại lệ `ZeroDivisionError` ngay trước khi vào nhánh kiểm tra dữ liệu. Tương tự, dòng 23 chia cho `token.supply` và dòng 24 chia cho `fair`.
   - **Đề xuất sửa:** Kiểm tra mẫu số trước khi chia; nếu `token.price <= 0` hoặc `token.supply <= 0`, gán `penalty = 0.0` (hoặc chặn gộp `combined = adjusted = fair = spread = None`), đồng thời kiểm tra `fair > 0` trước khi tính `spread`:
     ```python
     market_cap = token.price * token.supply / 1000
     if market_cap <= 0 or token.fdv < 0:
         penalty = 0.0
     else:
         ratio = token.fdv / market_cap
         penalty = min(.40, max(0, (ratio - 1.5) / 5))
     ```
2. **Chưa phòng vệ chia cho 0 trên giao diện tại `frontend/src/main.jsx`:**
   - **Hiện trạng (`frontend/src/main.jsx`, dòng 407):** `fmt(data.fdv / ((data.price * data.supply) / 1000))` sẽ trả về `Infinity` hoặc `NaN` nếu `price * supply == 0`.
   - **Đề xuất sửa:** Tính `const mcap = (data.price * data.supply) / 1000;` và hiển thị `"—"` nếu `!(mcap > 0)`.
3. **Chuỗi `history` ở chế độ `live` có thể ít hơn 90 điểm (`app/data/provider.py`):**
   - **Hiện trạng (`app/data/provider.py`, dòng 303):** `resolved_history = history if len(history) >= 7 else illustrative_history(...)`. Nếu API ngoài trả về từ 7 đến 89 ngày (ví dụ token mới hoặc thiếu ngày), `history` sẽ không đủ 90 phần tử như mô tả lý tưởng trong hợp đồng JSON (nhưng UI `slice(-days)` vẫn hoạt động bình thường).
   - **Đề xuất:** Chỉ chuyển sang `illustrative_history` nếu yêu cầu bắt buộc đủ 90 điểm, hoặc ghi nhận rõ trong tài liệu API là tối đa 90 điểm gần nhất (tối thiểu 7 điểm ở chế độ `live`).
4. **Thông tin bổ sung ở phần khung chung (`frontend/src/main.jsx`, dòng 492):**
   - Chuỗi `Ethereum / {data.sector}` ở vùng tiêu đề đầu trang đang cố định chữ `Ethereum` cho mọi token (`UNI`, `AAVE`, `ETH`, `LINK`); đây là phần khung giao diện dùng chung, cần thống nhất khi hoàn thiện dữ liệu mạng của từng token.

---

## 4. Phối hợp đầu vào – đầu ra với các thành viên khác

| Thành viên | Mảng phụ trách | Điểm ghép nối với Nguyễn Thị Cẩm Ly |
|---|---|---|
| **Mã Khánh Linh** | Dữ liệu token, API & `NVT` | Cung cấp `price`, `supply`, `fdv`, `history`, `sources` qua `/api/tokens/{symbol}` và quyết định trạng thái `null` khi thiếu `NVT`. |
| **Trần Ngọc Lương** | Mô hình định giá & Giá hợp lý | Cung cấp `combined` để nhân với `(1 - penalty)` thành `adjusted` và quy đổi ra `fair`. |
| **Nguyễn Minh** | Trọng số ngành, `Spread` & Theo dõi | Dùng `fair` và `spread` để phân loại 4 ngưỡng hiển thị trên thẻ *Chênh lệch giá* và bật cảnh báo thiếu `NVT` trên trang `overview`. |

---

## 5. Checklist kiểm thử và nghiệm thu

### Hạng mục 1: Logic Backend (`provider.py` & `engine.py`)
- [ ] `illustrative_history` trả về đúng `90` phần tử cho mỗi token, ngày dạng `"YYYY-MM-DD"` tăng dần nghiêm ngặt và `price > 0`.
- [ ] Điểm cuối cùng của `illustrative_history(symbol, price)` khớp chính xác với `price` đầu vào (làm tròn 2 chữ số thập phân).
- [ ] Khi `FDV / Market Cap <= 1,5`, `penalty == 0.0`.
- [ ] Khi `1,5 < FDV / Market Cap < 3,5`, `penalty` tính đúng công thức `(ratio - 1.5) / 5`.
- [ ] Khi `FDV / Market Cap >= 3,5`, `penalty` bị chặn trần tối đa ở `0.40` (`40%`).
- [ ] Đã kiểm tra và xử lý đề xuất sửa trường hợp biên `price == 0`, `supply == 0` để tránh `ZeroDivisionError`.

### Hạng mục 2: Giao diện Frontend & Định dạng `vi-VN` (`main.jsx`)
- [ ] Trang `overview` hiển thị đủ 4 thẻ chỉ số: *Giá thị trường*, *Giá hợp lý*, *Chênh lệch giá*, *Hệ số pha loãng*.
- [ ] Định dạng số tuân thủ `vi-VN`: giá hiển thị 2 chữ số thập phân kèm `USD`; `Chênh lệch giá` và `Hệ số pha loãng` hiển thị 1 chữ số thập phân kèm `%`.
- [ ] Biểu đồ `History` chuyển đổi mượt giữa 3 khung `7 ngày`, `30 ngày`, `90 ngày` và giữ trạng thái `aria-pressed`.
- [ ] Khi `fair == null` (`LINK`): thẻ *Giá hợp lý* và *Chênh lệch giá* hiển thị `—`, khối thông báo thiếu `NVT` xuất hiện, đồng thời đường `ReferenceLine` và chú giải *Giá hợp lý hiện tại* được ẩn.

### Hạng mục 3: Kiểm thử tự động & Kiểm thử chéo 4 token
- [x] Hoàn thiện bộ kiểm thử tự động [tests/test_overview_and_dilution.py](../tests/test_overview_and_dilution.py) và chạy `pytest` đạt toàn bộ test case.
- [ ] Kiểm tra chéo phản hồi API và giao diện cho cả 4 token:
  - `UNI`: tỷ lệ `FDV / Market Cap ≈ 1,61` lần → `penalty ≈ 2,26%` (hiển thị `2,3%`), `fair ≈ 11,72 USD`, `spread ≈ +21,6%`, có đường tham chiếu trên biểu đồ.
  - `AAVE`: tỷ lệ `FDV / Market Cap ≈ 1,07` lần → `penalty = 0,0%`, `fair ≈ 178,37 USD`, `spread ≈ +3,9%`, có đường tham chiếu trên biểu đồ.
  - `ETH`: tỷ lệ `FDV / Market Cap = 1,00` lần → `penalty = 0,0%`, `fair ≈ 2.310,27 USD`, `spread ≈ +42,0%`, có đường tham chiếu trên biểu đồ.
  - `LINK`: tỷ lệ `FDV / Market Cap ≈ 1,54` lần → `penalty ≈ 0,77%` (hiển thị `0,8%`), `fair = null`, `spread = null`, ẩn đường tham chiếu và giữ nguyên 90 điểm lịch sử giá.
- [ ] Chạy `docker compose up --build -d --wait` và kiểm tra trực tiếp trên trình duyệt tại `http://localhost:8501` trên cả màn hình rộng và hẹp (`<= 760 px`).

---

[Phân chia công việc](phan-chia-cong-viec.md) · [Quy ước khung giao diện và JSON](quy-uoc-khung-giao-dien-va-json.md) · [Chương báo cáo Tổng quan giá và pha loãng](report/chapters/tong-quan-gia-va-pha-loang.md)
