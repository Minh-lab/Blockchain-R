# Phân chia công việc nhóm Blockchain-R

Phân công cho phiên bản React và FastAPI được trình bày theo thứ tự Lương → Linh → Minh → Ly. Lương, Linh và Ly phụ trách ba phần phát triển chính. Minh phụ trách một đợt đối chiếu kết quả và ghi nhận nghiệm thu.

| Nội dung | Trần Ngọc Lương | Mã Khánh Linh | Nguyễn Minh | Nguyễn Thị Cẩm Ly |
|---|---|---|---|---|
| Vai trò | Giao diện và trải nghiệm sử dụng | Dữ liệu và API | Đối chiếu bản demo | Mô hình và tổng hợp định giá |
| Nhiệm vụ | Xây dashboard React và shadcn/ui, bộ chọn token, biểu đồ, bảng chi tiết, danh sách theo dõi và bố cục di động | Quản lý bộ dữ liệu, định danh token, chuẩn hóa đơn vị và phản hồi FastAPI. Khi tích hợp nguồn thực, bổ sung kết nối API, thời điểm dữ liệu và bộ đệm | Chạy hai kịch bản UNI và LINK. Đối chiếu số trên giao diện với kết quả mẫu rồi ghi ngắn gọn các điểm đạt hoặc sai khác | Tính NVT, bội số ngành và DCF. Gộp theo trọng số, điều chỉnh pha loãng, tính giá hợp lý và Spread. Xử lý thiếu đầu vào |
| Bàn giao | Màn hình có thể thao tác trên localhost, đủ trạng thái đang tải, có dữ liệu và lỗi | Danh mục token, hợp đồng JSON, ví dụ phản hồi đủ và thiếu dữ liệu | Một bảng nghiệm thu gồm kịch bản, kết quả mong đợi, kết quả quan sát và ghi chú | Hàm Python cùng bộ số liệu đối chiếu cho mỗi mô hình và kết quả tổng hợp |
| Tiêu chí hoàn thành | Đổi token cập nhật đúng biểu đồ và bảng, thao tác được trên màn hình hẹp | Mã token hợp lệ trả đúng tài sản, mã lạ trả 404, trường thiếu trả null | Xác nhận UNI có kết quả gộp và LINK hiển thị lý do thiếu NVT | Trọng số mỗi ngành cộng thành 100%, kết quả đúng đơn vị và không gộp khi thiếu mô hình bắt buộc |

## Phối hợp khi tích hợp

1. Linh và Ly thống nhất tên trường, đơn vị và cách biểu diễn dữ liệu thiếu. Linh cung cấp ví dụ JSON để Lương dựng giao diện.
2. Ly bàn giao kết quả tính mẫu. Linh nối hàm định giá vào FastAPI, Lương nối các màn hình với API và chạy bằng Docker Compose.
3. Minh kiểm tra hai kịch bản trên bản đã ghép, ghi nhận kết quả và chuyển lỗi cho người phụ trách tương ứng.

[Kiến trúc ứng dụng](cong-nghe-va-to-chuc-he-thong.md)
