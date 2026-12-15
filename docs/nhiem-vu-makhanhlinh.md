# Nhiệm vụ thực hiện — Mã Khánh Linh (Blockchain-R)

Tài liệu này tổng hợp phạm vi công việc, đầu việc chi tiết, tiêu chí kiểm thử và sản phẩm đã triển khai của **Mã Khánh Linh** trong dự án **Blockchain-R**, cập nhật theo bảng [phân chia công việc](phan-chia-cong-viec.md) mới nhất cùng [quy ước khung giao diện và JSON](quy-uoc-khung-giao-dien-va-json.md) và [đặc tả chức năng & Use Case](dac-ta-chuc-nang-va-use-case.md).

## 1. Phạm vi phụ trách

- **Mảng chức năng chính:** **Dữ liệu token, API & `NVT`** (dữ liệu on-chain, giao thức DeFi, API FastAPI, mô hình `NVT`, bảng *Dữ liệu đầu vào* và trạng thái đang tải / lỗi kết nối).
- **Vị trí trong kiến trúc hệ thống:** Lớp dữ liệu (**Data Layer**), cổng giao tiếp API giữa backend Python với giao diện React và thành phần tính vốn hóa theo lưu lượng mạng (`NVT`).
- **Nhóm chức năng & Use Case tương ứng:** **F02** (Thu thập và chuẩn hóa dữ liệu), phần `NVT` của **F03**, **F06** (Xử lý trường `null` khi thiếu dữ liệu) và **UC02** (Thu thập dữ liệu).
- **Các tệp mã nguồn & báo cáo liên quan trực tiếp:**
  - `app/data/demo.py` — Cấu trúc `Token` và bộ dữ liệu chuẩn hóa dự phòng của 4 token.
  - `app/data/cache.py` — Bộ đệm tệp cục bộ theo TTL (`1.800 giây`) hạn chế lỗi `HTTP 429`.
  - `app/data/provider.py` — Bộ thu thập dữ liệu thị trường từ CoinGecko API v3 và DeFiLlama API kèm chuỗi dự phòng (`live` → `cache` → `stale_cache` → `demo`).
  - `app/api.py` — Máy chủ FastAPI cung cấp các endpoint JSON và phục vụ giao diện tĩnh.
  - `app/valuation/engine.py` — Phần tính mô hình `NVT` và xử lý điều kiện biên khi thiếu khối lượng on-chain.
  - `frontend/src/main.jsx` — Phần hiển thị trang và tab **Dữ liệu đầu vào** (`inputs`), trạng thái **Đang tải dữ liệu…** và thông báo **Lỗi kết nối** kèm nút **Thử lại**.
  - `tests/test_data_and_api.py` — Bộ kiểm thử tự động cho bộ đệm, lớp dữ liệu, mô hình `NVT` và hợp đồng JSON của API.
  - [report/chapters/du-lieu-api-va-nvt.md](report/chapters/du-lieu-api-va-nvt.md) — Chương báo cáo phần dữ liệu token, API và mô hình `NVT` soạn theo quy chuẩn `AGENTS.md`.

---

## 2. Chi tiết các đầu việc thực hiện

### 2.1. Chuẩn hóa dữ liệu token, thu thập API ngoài và bộ đệm (`app/data/`)

Xây dựng và kiểm soát tính nhất quán của tập dữ liệu đầu vào cho 4 token đại diện 4 nhóm ngành blockchain. Mọi chỉ số được quy đổi về đơn vị thống nhất trước khi chuyển sang bộ định giá (`app/valuation/engine.py`):

| Token | Tên dự án | Lĩnh vực (`sector`) | Giá (`USD`) | Cung lưu hành (`triệu`) | FDV (`tỷ USD`) | Giao dịch on-chain/ngày (`triệu USD`) | Doanh thu năm (`triệu USD`) | P/S ngành | TVL (`tỷ USD`) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `UNI` | Uniswap | DEX | 14,25 | 620 | 14,25 | 157 | 560 | 19 | 4,7 |
| `AAVE` | Aave | Lending | 185,40 | 15 | 2,9664 | 65 | 210 | 18 | 12,8 |
| `ETH` | Ethereum | Layer 1 | 3.280,00 | 120 | 393,60 | 6.700 | 6.200 | 23 | 52,6 |
| `LINK` | Chainlink | Oracle / Infra | 16,90 | 650 | 16,90 | `None` (thiếu) | 390 | 21 | `None` (thiếu) |

**Các yêu cầu bắt buộc đã triển khai:**
- Thu thập dữ liệu thị trường thực từ **CoinGecko API v3** (giá, cung lưu hành, FDV, chuỗi lịch sử 90 ngày) và **DeFiLlama API** (TVL giao thức/chuỗi, doanh thu ngoại suy từ 30 ngày × 12). Khối lượng giao dịch trên chuỗi dùng cho `NVT` hiện là giá trị giả định của đề tài.
- Vận hành bộ đệm tệp cục bộ `LocalFileCache` với `TTL = 1.800 giây` (30 phút) để hạn chế lỗi giới hạn truy vấn (`HTTP 429 Rate Limit`) và dự phòng an toàn qua `stale_cache` hoặc `demo.py` khi mất kết nối.
- Giữ nguyên giá trị `None` (trả ra JSON là `null`) cho `volume` và `tvl` của `LINK`; tuyệt đối **không** thay thế bằng `0`.
- Phân biệt rõ **khối lượng giao dịch on-chain** (dùng cho mô hình `NVT`) với khối lượng giao dịch trên sàn tập trung (CEX).
- Tên `sector` của từng token khớp chính xác với 4 khóa trong `WEIGHTS` (`DEX`, `Lending`, `Layer 1`, `Oracle / Infra`).

### 2.2. Xây dựng và duy trì API FastAPI (`app/api.py`)

Đảm bảo máy chủ API đáp ứng đúng hợp đồng JSON chung của cả nhóm:

1. **`GET /api/health`** → trả HTTP `200` với `{"status": "ok"}`, phục vụ `HEALTHCHECK` của Docker.
2. **`GET /api/tokens`** → trả danh mục 4 token `[{"symbol": "UNI", "name": "Uniswap", "sector": "DEX"}, ...]`.
3. **`GET /api/tokens/{symbol}`** (hỗ trợ tham số tùy chọn `?refresh=true`):
   - Không phân biệt chữ hoa/thường (`symbol.upper()`).
   - Trả HTTP `404` với `{"detail": "Không tìm thấy token"}` khi mã không tồn tại.
   - Trả đầy đủ toàn bộ khóa theo hợp đồng JSON chung (`symbol`, `name`, `sector`, `price`, `supply`, `fdv`, `volume`, `revenue`, `ps`, `tvl`, `models`, `total`, `penalty`, `adjusted`, `fair`, `spread`, `weights`, `history`, `demo`) kèm siêu dữ liệu mở rộng (`data_status`, `updated_at`, `sources`).
   - Với `LINK`, giữ nguyên `"So sánh ngành"` và `"DCF"`, đồng thời trả `null` cho `"NVT"`, `total`, `adjusted`, `fair`, `spread`.
4. Phục vụ giao diện tĩnh tại `/` và tài liệu tương tác Swagger UI tại `/api/docs`.

### 2.3. Công thức mô hình `NVT` và xử lý thiếu dữ liệu (`app/valuation/engine.py`)

- Tính vốn hóa ước tính theo hoạt động mạng từ khối lượng giao dịch trên chuỗi mỗi ngày (đơn vị `triệu USD`) với mốc `NVT` chuẩn hóa bằng `60` (thuộc dải tham chiếu `55–65`):
  - `NVT = None` nếu `token.volume is None` hoặc `token.volume <= 0`.
  - Ngược lại: `NVT = token.volume * 60 / 1000` (đơn vị `tỷ USD`).
- Trên dữ liệu minh họa: `UNI` = `9,42 tỷ USD`, `AAVE` = `3,90 tỷ USD`, `ETH` = `402,00 tỷ USD`, `LINK` = `None` (`null`).
- Khi `NVT` là `None`, bộ định giá không gộp vốn hóa và giữ `total`, `adjusted`, `fair`, `spread` bằng `None` để tránh làm lệch kết quả.

### 2.4. Hiển thị bảng Dữ liệu đầu vào, trạng thái tải và lỗi kết nối (`frontend/src/main.jsx`)

- **Bảng Dữ liệu đầu vào (`page === "inputs"` và `tab === "inputs"`):**
  - Hiển thị đầy đủ 7 chỉ số (*Cung lưu hành*, *Doanh thu giao thức mỗi năm*, *Giao dịch on-chain mỗi ngày*, *Tổng giá trị khóa*, *FDV*, *Vốn hóa trước điều chỉnh*, *Vốn hóa sau điều chỉnh*) kèm cột **Nguồn dữ liệu**, thanh trạng thái dữ liệu, thời điểm cập nhật (`vi-VN`) và nút **Làm mới dữ liệu**.
  - Khi `volume == null` hoặc `tvl == null`: hiển thị chuỗi **`Thiếu dữ liệu`**; khi `total == null` hoặc `adjusted == null`: hiển thị ký tự **`—`**.
- **Trạng thái đang tải và lỗi kết nối:**
  - Khi đang gọi API: hiển thị thông báo trạng thái `role="status"` (`Đang tải dữ liệu…`).
  - Khi không kết nối được máy chủ hoặc HTTP lỗi: hiển thị khung cảnh báo `role="alert"` bằng tiếng Việt rõ ràng (*Không kết nối được máy chủ. Vui lòng thử lại.* / *Không tải được dữ liệu từ máy chủ.*) kèm nút **`Thử lại`** để gọi lại yêu cầu mà không cần tải lại cả trang.

---

## 3. Phối hợp đầu vào – đầu ra với các thành viên khác

| Thành viên | Mảng phụ trách (mới) | Điểm ghép nối với Mã Khánh Linh |
|---|---|---|
| **Trần Ngọc Lương** | Mô hình định giá (`So sánh ngành`, `DCF`) & Giá hợp lý | Nhận đối tượng `Token` từ `app/data/` và kết quả `models["NVT"]` để gộp 3 mô hình theo trọng số ngành và quy đổi giá hợp lý. |
| **Nguyễn Minh** | Trọng số ngành, `Spread` & Theo dõi | Nhận `weights`, `spread`, `fair`, `models["NVT"]` từ `/api/tokens/{symbol}` để phân loại 4 ngưỡng `Spread` và bật cảnh báo thiếu `NVT`. |
| **Nguyễn Thị Cẩm Ly** | Tổng quan giá & Pha loãng | Nhận `price`, `supply`, `fdv`, `fair`, `spread`, `penalty`, `history` từ `/api/tokens/{symbol}` để hiển thị 4 thẻ chỉ số, mức phạt pha loãng và biểu đồ giá 7/30/90 ngày. |

---

## 4. Checklist thực hiện và kiểm thử

### Kiểm tra mã nguồn, hợp đồng JSON và báo cáo
- [x] Chuẩn hóa dữ liệu 4 token, kết nối CoinGecko/DeFiLlama và bộ đệm tệp cục bộ TTL `1.800 giây` (`app/data/`).
- [x] Kiểm tra 3 endpoint `/api/health`, `/api/tokens`, `/api/tokens/{symbol}` và quy tắc `null` trong `app/api.py`.
- [x] Kiểm tra công thức `NVT` và điều kiện `volume is None or volume <= 0` trong `app/valuation/engine.py`.
- [x] Kiểm tra bảng *Dữ liệu đầu vào*, trạng thái đang tải và lỗi kết nối trong `frontend/src/main.jsx`.
- [x] Hoàn thành bộ kiểm thử tự động trong `tests/test_data_and_api.py`.
- [x] Hoàn thành chương báo cáo [du-lieu-api-va-nvt.md](report/chapters/du-lieu-api-va-nvt.md) theo chuẩn `AGENTS.md`.

### Kiểm thử chạy thực tế qua Docker
Khởi chạy dự án và chạy bộ test tự động từ thư mục `Blockchain-R`:

```powershell
docker compose up --build -d --wait
docker run --rm -v "${PWD}/tests:/opt/blockchain-r/tests:ro" blockchain-r-web python -m unittest discover -s tests -v
```

Các kịch bản kiểm tra tay trên trình duyệt và Swagger (`http://localhost:8501/api/docs`):
- [ ] `GET /api/health` → `200`, `{"status": "ok"}`.
- [ ] `GET /api/tokens` → `200`, đủ 4 token `UNI`, `AAVE`, `ETH`, `LINK`.
- [ ] `GET /api/tokens/uni` (chữ thường) → `200`, `"symbol": "UNI"`, lần 1 `"live"`, lần 2 `"cache"`.
- [ ] `GET /api/tokens/XYZ` → `404`, `{"detail": "Không tìm thấy token"}`.
- [ ] `GET /api/tokens/LINK` → `volume`, `tvl`, `models["NVT"]`, `total`, `adjusted`, `fair`, `spread` đều là `null`, còn `"So sánh ngành"` và `"DCF"` hợp lệ.
- [ ] Trên giao diện `http://localhost:8501`: kiểm tra bảng **Dữ liệu đầu vào**, nút **Làm mới dữ liệu**, cảnh báo thiếu dữ liệu của `LINK`, trạng thái *Đang tải dữ liệu…* và lỗi kết nối + nút *Thử lại* khi dừng container backend.

---

[Phân chia công việc](phan-chia-cong-viec.md) · [Quy ước khung giao diện và JSON](quy-uoc-khung-giao-dien-va-json.md) · [Chương báo cáo Dữ liệu, API và NVT](report/chapters/du-lieu-api-va-nvt.md)
