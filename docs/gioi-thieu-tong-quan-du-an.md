# Giới thiệu tổng quan dự án Blockchain-R

## 1. Phần mềm này là gì?

**Blockchain-R** là một ứng dụng web (giao diện React kết hợp máy chủ FastAPI) giúp người dùng **tra cứu và ước tính giá trị hợp lý của các token tiền mã hóa**. Thay vì chỉ nhìn vào giá giao dịch trên sàn, phần mềm tự động tính ra mức *Giá hợp lý* dựa trên dữ liệu tài chính và hoạt động on-chain của từng dự án, rồi so sánh xem giá thị trường hiện tại đang cao hơn hay thấp hơn bao nhiêu.

## 2. Tại sao lại có phần mềm này?

- **Giá token trên sàn dễ bị nhiễu:** Giá thị trường biến động mạnh theo tâm lý, khiến người tìm hiểu khó biết một token đang đắt hay rẻ so với giá trị thực tế của giao thức đứng sau nó.
- **Một công thức đơn lẻ không phù hợp cho mọi dự án:** Một sàn giao dịch phi tập trung (`DEX`) có cách tạo giá trị khác với một nền tảng cho vay (`Lending`) hay một mạng lưới nền tảng (`Layer 1`). Vì vậy cần kết hợp nhiều mô hình định giá theo đúng đặc thù từng lĩnh vực.
- **Rủi ro pha loãng nguồn cung:** Nhiều token có vốn hóa lưu hành nhỏ nhưng định giá pha loãng hoàn toàn (`FDV`) rất lớn, dễ gây áp lực giảm giá khi token được mở khóa thêm. Phần mềm ra đời để đưa yếu tố này vào phép tính một cách minh bạch.

## 3. Các chức năng phần mềm cung cấp

1. **Tra cứu và chọn token:** Tìm nhanh theo tên hoặc ký hiệu (bản demo hiện có 4 token tiêu biểu thuộc 4 nhóm ngành: `UNI`, `AAVE`, `ETH`, `LINK`).
2. **Xem 4 chỉ số tổng quan:** Hiển thị *Giá thị trường*, *Giá hợp lý*, *Chênh lệch giá* (`Spread` tính theo `%` kèm nhãn đánh giá theo 4 ngưỡng) và *Hệ số pha loãng*.
3. **Biểu đồ diễn biến giá:** Vẽ đường giá mô phỏng theo khung `7`, `30` hoặc `90` ngày kèm đường nét đứt thể hiện mức *Giá hợp lý* hiện tại.
4. **Định giá kết hợp 3 mô hình & trọng số ngành:**
   - Tính đồng thời 3 mô hình: **So sánh ngành** (`Doanh thu × P/S`), **NVT** (`Giao dịch on-chain/ngày × 60`) và **DCF** (chiết khấu dòng tiền từ doanh thu năm với `g = 3%`, `r = 20%`).
   - Gộp kết quả theo **ma trận trọng số** của 4 lĩnh vực (`DEX`, `Lending`, `Layer 1`, `Oracle / Infra`) và trừ **mức phạt pha loãng** (tối đa `40%` khi `FDV / Vốn hóa > 1,5`).
5. **Giải thích chi tiết số liệu:** Cho phép mở 3 bảng *Mô hình định giá*, *Dữ liệu đầu vào* (cung lưu hành, doanh thu, giao dịch on-chain, TVL, FDV) và *Trọng số ngành* để kiểm tra cách tính từng con số.
6. **Xử lý minh bạch khi thiếu dữ liệu:** Nếu một chỉ số đầu vào bị khuyết (như `LINK` đang thiếu giao dịch on-chain để tính `NVT`), hệ thống vẫn giữ kết quả của các mô hình còn lại và thông báo rõ lý do chưa gộp giá hợp lý.
7. **Danh sách theo dõi:** Cho phép đánh dấu các token quan tâm và lưu trực tiếp trên trình duyệt (`localStorage`) để mở lại nhanh.

## 4. Phần mềm này giúp ích gì?

- **Ra quyết định có cơ sở hơn:** Giúp người dùng nhìn thấy ngay mức chênh lệch (`Spread`) giữa giá thị trường và giá ước tính thay vì đoán cảm tính.
- **Minh bạch toàn bộ căn cứ tính toán:** Không chỉ đưa ra một con số cuối cùng, phần mềm chỉ rõ từng mô hình đóng góp bao nhiêu, giả định tăng trưởng/chiết khấu là gì và dữ liệu nào đang thiếu.
- **Tiết kiệm thời gian tổng hợp:** Tự động hóa quy trình thu thập chỉ số, áp trọng số theo ngành và tính điều chỉnh pha loãng chỉ bằng một lần chọn token trên giao diện web.

---

[Tổng quan chức năng chi tiết](tong-quan-chuc-nang-ung-dung.md) · [Đặc tả chức năng & Use Case](dac-ta-chuc-nang-va-use-case.md) · [Phân chia công việc](phan-chia-cong-viec.md)
