# Đặc tả chức năng và biểu đồ Use Case tổng quát Blockchain-R

Tài liệu này mô tả chi tiết các nhóm chức năng của ứng dụng **Blockchain-R** theo hướng ngắn gọn, dễ hiểu, đồng thời trình bày biểu đồ Use Case tổng quát và mối liên hệ giữa tác nhân với từng ca sử dụng trong hệ thống.

## 1. Đặc tả chức năng

Hệ thống Blockchain-R được chia thành sáu nhóm chức năng chính, bám sát luồng thao tác của người dùng từ lúc chọn token đến khi đọc kết quả định giá.

### Bảng tổng hợp chức năng

| Mã | Nhóm chức năng | Mục tiêu chính | Đầu vào | Đầu ra |
|---|---|---|---|---|
| F01 | Tra cứu và chọn token | Giúp người dùng tìm đúng tài sản mã hóa cần phân tích | Tên hoặc ký hiệu token (`UNI`, `AAVE`, `ETH`, `LINK`) | Token được chọn làm đối tượng định giá trên toàn dashboard |
| F02 | Thu thập và chuẩn hóa dữ liệu | Cung cấp đầy đủ chỉ số thị trường và giao thức với đơn vị thống nhất | Mã token đã chọn | Giá, cung lưu hành, FDV, doanh thu năm, giao dịch on-chain, TVL và trạng thái dữ liệu |
| F03 | Định giá theo ba mô hình | Ước tính vốn hóa hợp lý theo nhiều góc nhìn và trừ rủi ro pha loãng | Dữ liệu đầu vào từ F02 và nhóm ngành | Vốn hóa từng mô hình (So sánh ngành, NVT, DCF), trọng số, mức phạt pha loãng và giá hợp lý |
| F04 | So sánh giá và phân loại | Đánh giá mức chênh lệch giữa giá thị trường và giá hợp lý | Thị giá và giá hợp lý dương, cùng đơn vị USD | Chỉ số `Spread (%)` và nhãn phân loại theo bốn ngưỡng |
| F05 | Hiển thị trực quan và theo dõi | Trình bày kết quả dễ đọc và hỗ trợ lưu token quan tâm | Kết quả JSON từ máy chủ | 4 thẻ chỉ số, biểu đồ giá 7/30/90 ngày, 3 bảng chi tiết và danh sách theo dõi |
| F06 | Xử lý khi thiếu dữ liệu | Tránh hiển thị sai lệch khi một chỉ số đầu vào bị khuyết | Tập dữ liệu có trường `null` (ví dụ `LINK`) | Giữ các mô hình tính được, để trống giá gộp/`Spread` và nêu rõ nguyên nhân |

### Chi tiết từng chức năng

#### F01. Tra cứu và chọn token
- Người dùng có thể chọn nhanh token ở thanh bên (sidebar) hoặc mở hộp thoại **Tìm token** để lọc theo tên hay ký hiệu.
- Khi chuyển sang token khác, toàn bộ thẻ chỉ số, biểu đồ và bảng chi tiết được cập nhật đồng bộ theo token mới.

#### F02. Thu thập và chuẩn hóa dữ liệu
- Ở bản demo hiện tại, máy chủ FastAPI đọc bộ dữ liệu minh họa đặt sẵn cho bốn token (`UNI`, `AAVE`, `ETH`, `LINK`).
- Ở giai đoạn kết nối nguồn thực (dự kiến), hệ thống lấy dữ liệu thị trường từ **CoinGecko** và dữ liệu giao thức từ **DeFiLlama**, đồng thời lưu đệm trong `1.800 giây` để hạn chế gọi API lặp lại.

#### F03. Định giá theo ba mô hình và điều chỉnh pha loãng
Hệ thống tính vốn hóa ước tính theo ba phương pháp độc lập rồi gộp theo trọng số của từng nhóm ngành:
1. **So sánh ngành:** `Doanh thu năm × P/S trung vị ngành`.
2. **NVT:** `Giá trị giao dịch on-chain mỗi ngày × 60` (dải tham chiếu 55–65).
3. **DCF:** `Doanh thu năm × (1 + g) / (r − g)` với giả định tăng trưởng `g = 3%` và chiết khấu `r = 20%`.

| Nhóm ngành | So sánh ngành | NVT | DCF |
|---|---:|---:|---:|
| DEX | 35% | 25% | 40% |
| Lending | 35% | 20% | 45% |
| Layer 1 / Layer 2 | 20% | 60% | 20% |
| Oracle / Infra | 40% | 40% | 20% |

Sau khi gộp vốn hóa theo trọng số, nếu tỷ lệ `FDV / vốn hóa thị trường` vượt quá `1,5` lần, hệ thống áp dụng hệ số phạt pha loãng theo công thức `min(0,40, max(0, (FDV / vốn_hóa − 1,5) / 5))` (tối đa `40%`), rồi chia vốn hóa sau điều chỉnh cho cung lưu hành để thu được **Giá hợp lý**.

#### F04. So sánh giá và phân loại Spread
Khi cả giá thị trường và giá hợp lý đều hợp lệ, hệ thống tính `Spread (%) = (giá thị trường − giá hợp lý) / giá hợp lý × 100` và gắn nhãn hiển thị:

| Khoảng Spread | Nhãn hiển thị |
|---|---|
| Nhỏ hơn `-20%` | Thấp hơn vùng giá ước tính |
| Từ `-20%` đến `+20%` (gồm hai đầu mút) | Trong vùng giá ước tính |
| Trên `+20%` đến `+50%` (gồm `+50%`) | Cao hơn vùng giá ước tính |
| Trên `+50%` | Cao hơn nhiều so với vùng ước tính |

#### F05. Hiển thị trực quan và danh sách theo dõi
- **Tổng quan:** Gồm 4 thẻ chỉ số (*Giá thị trường*, *Giá hợp lý*, *Chênh lệch giá*, *Hệ số pha loãng*) và biểu đồ đường giá mô phỏng 7, 30 hoặc 90 ngày kèm đường nét đứt thể hiện giá hợp lý.
- **Chi tiết:** Ba tab *Mô hình định giá*, *Dữ liệu đầu vào* và *Trọng số ngành* giúp người dùng kiểm tra công thức và số liệu gốc.
- **Danh sách theo dõi:** Nút *Theo dõi* lưu danh sách token quan tâm vào `localStorage` của trình duyệt để mở lại nhanh ở trang *Danh sách theo dõi*.

#### F06. Xử lý khi thiếu dữ liệu
- Nếu một trường đầu vào bắt buộc bị thiếu (như `LINK` chưa có khối lượng giao dịch on-chain), hệ thống vẫn tính và hiển thị hai mô hình còn lại (*So sánh ngành* và *DCF*), đồng thời để trống giá hợp lý gộp và `Spread` kèm thông báo lý do rõ ràng.

---

## 2. Biểu đồ Use Case tổng quát

Biểu đồ dưới đây thể hiện phạm vi tương tác giữa **Người dùng**, hệ thống **Blockchain-R** và hai hệ thống dữ liệu ngoài dự kiến (**CoinGecko**, **DeFiLlama**).

![Biểu đồ use case tổng quát Blockchain-R](../assets/minh-hoa/use-case-tong-quat.png)

### Sơ đồ quan hệ Use Case (Mermaid)

```mermaid
flowchart LR
    U["Người dùng"]
    CG["«hệ thống» CoinGecko"]
    DL["«hệ thống» DeFiLlama"]

    subgraph App["Ứng dụng Blockchain-R"]
        UC01(["UC01: Tra cứu tài sản"])
        UC05(["UC05: Xem kết quả định giá"])
        UC03(["UC03: Ước tính giá hợp lý"])
        UC02(["UC02: Thu thập dữ liệu"])
        UC04(["UC04: So sánh giá"])
    end

    U --- UC01
    U --- UC05
    UC05 -.->|"«include»"| UC03
    UC03 -.->|"«include»"| UC02
    UC04 -.->|"«extend» [Có thị giá và giá hợp lý hợp lệ]"| UC05
    UC02 --- CG
    UC02 --- DL
```

### Giải thích tác nhân và các Use Case

| Thành phần | Vai trò / Mô tả ngắn |
|---|---|
| **Người dùng** | Tác nhân chính trực tiếp tra cứu token, yêu cầu xem kết quả định giá và kiểm tra căn cứ tính toán. |
| **CoinGecko** | Hệ thống ngoài (giai đoạn mở rộng) cung cấp thông tin nhận dạng, thị giá, vốn hóa, cung lưu hành và FDV. |
| **DeFiLlama** | Hệ thống ngoài (giai đoạn mở rộng) cung cấp TVL, phí và doanh thu giao thức. |
| **UC01 — Tra cứu tài sản** | Cho phép tìm theo tên hoặc ký hiệu và chọn đúng tài sản để định giá (tương ứng F01). |
| **UC02 — Thu thập dữ liệu** | Lấy dữ liệu thị trường và giao thức theo mã tài sản, kiểm tra bộ đệm và ghi nhận trường thiếu (tương ứng F02, F06). |
| **UC03 — Ước tính giá hợp lý** | Chạy ba mô hình, gộp theo trọng số ngành, trừ mức phạt pha loãng và quy đổi ra giá hợp lý (tương ứng F03). |
| **UC04 — So sánh giá** | Mở rộng cho UC05 khi có đủ thị giá và giá hợp lý hợp lệ để tính `Spread` và gán nhãn (tương ứng F04). |
| **UC05 — Xem kết quả định giá** | Hiển thị toàn bộ chỉ số, biểu đồ, bảng chi tiết và thông báo thiếu dữ liệu nếu có (tương ứng F05, F06). |

---

[Đặc tả chi tiết từng Use Case](dac-ta-use-case.md) · [Tổng quan chức năng](tong-quan-chuc-nang-ung-dung.md) · [Phân chia công việc](phan-chia-cong-viec.md)
