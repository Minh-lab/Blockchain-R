# Mô hình định giá và giá hợp lý

Chương này trình bày cách hệ thống ước tính vốn hóa hợp lý của một token và quy đổi kết quả thành giá trên mỗi token. Nội dung tập trung vào mô hình so sánh ngành, mô hình chiết khấu dòng tiền và ma trận trọng số theo lĩnh vực. Mô hình giá trị mạng trên khối lượng giao dịch (Network Value to Transactions, NVT) và hệ số phạt pha loãng chỉ được nhắc đến ở vai trò đầu vào của phép tính gộp.

## Mô hình so sánh ngành

Định giá so sánh ngành (relative multiples) ước tính vốn hóa dựa trên bội số mà thị trường đang trả cho các giao thức cùng lĩnh vực. Đề tài sử dụng bội số giá trên doanh thu (price-to-sales, P/S). Mô hình nhận hai đầu vào là doanh thu giao thức theo năm và bội số P/S giả định của đề tài:

$$
V_{SS} = \frac{R \times PS}{1000} \tag{x-1}
$$

Trong đó $V_{SS}$ là vốn hóa ước tính (tỷ USD), $R$ là doanh thu giao thức theo năm (triệu USD) và $PS$ là bội số P/S giả định. Phép chia cho 1000 đổi đơn vị từ triệu sang tỷ USD. Tài liệu nội bộ của đề tài ngoại suy doanh thu năm từ 30 ngày gần nhất nhân 12.

Với dữ liệu minh họa của `UNI` ($R = 560$, $PS = 19$), mô hình cho vốn hóa 10,64 tỷ USD. Giá trị P/S của từng token là giả định của đề tài, được cấu hình trong mã nguồn và chưa được tính từ một tập giao thức so sánh.

### Giới hạn của việc chỉ dùng P/S

Tài liệu nội bộ định nghĩa thêm bội số giá trên phí (P/F) và giá trên tổng giá trị khóa (total value locked, TVL), viết tắt P/TVL. Công thức tính vốn hóa hợp lý trong cùng tài liệu chỉ sử dụng P/S, và mã nguồn làm theo công thức này. Vì vậy, kết quả chưa phản ánh quy mô tài sản khóa của các giao thức cho vay và sàn giao dịch phi tập trung. Việc bổ sung P/TVL là hướng mở rộng có thể xem xét.

## Mô hình chiết khấu dòng tiền

Chiết khấu dòng tiền (Discounted Cash Flow, DCF) ước tính giá trị hiện tại của dòng tiền mà giao thức có thể tạo ra trong tương lai. Đề tài dùng dạng tăng trưởng đều Gordon (Gordon growth model) [1]:

$$
V_{DCF} = \frac{R \times (1 + g)}{(r - g) \times 1000} \tag{x-2}
$$

Trong đó $r = 20\%$ là tỷ suất chiết khấu (tài liệu nội bộ gọi là chi phí vốn, WACC) và $g = 3\%$ là tốc độ tăng trưởng dài hạn. Cả hai là giả định của đề tài. Mô hình chỉ có nghĩa khi $r > g$.

Tài liệu nội bộ chọn $r = 20\%$, cao hơn đáng kể chi phí vốn bình quân toàn thị trường cổ phiếu Mỹ là 6,96% theo dữ liệu tháng 1/2026 [2], để phản ánh biến động giá, rủi ro lỗ hổng hợp đồng thông minh (smart contract) và rủi ro pháp lý. Với hai giá trị trên, công thức (x-2) tương đương nhân doanh thu năm với khoảng 6,06. Với `UNI`, kết quả là 3,39 tỷ USD.

Kết quả DCF nhạy với tỷ suất chiết khấu. Theo phép tính minh họa, giảm $r$ xuống 15% làm vốn hóa tăng khoảng 42%, còn tăng $r$ lên 25% làm vốn hóa giảm khoảng 23%.

Mô hình dùng doanh thu giao thức thay cho dòng tiền. Cách làm này bỏ qua chi phí vận hành và phần doanh thu không thuộc về người nắm giữ token, nên có thể ước tính cao hơn giá trị thực nhận.

## Trọng số theo lĩnh vực

Mỗi lĩnh vực tạo giá trị theo cách khác nhau, nên hệ thống không áp dụng một bộ trọng số chung. Bảng x.1 trình bày cấu hình của đề tài.

Bảng x.1 Trọng số của ba mô hình theo lĩnh vực

| Lĩnh vực | So sánh ngành | NVT | DCF | Cơ sở phân bổ |
|---|---|---|---|---|
| `DEX` | 35% | 25% | 40% | Dòng tiền từ phí giao dịch tương đối minh bạch |
| `Lending` | 35% | 20% | 45% | Thu nhập lãi vay ổn định, tài sản thế chấp lớn |
| `Layer 1` | 20% | 60% | 20% | Giá trị phụ thuộc chủ yếu vào lưu lượng giao dịch on-chain |
| `Oracle / Infra` | 40% | 40% | 20% | Giá trị gắn với nhu cầu truy vấn dữ liệu từ các ứng dụng tích hợp |

Điểm cần đọc trong Bảng x.1 là mô hình chiếm trọng số lớn nhất thay đổi theo lĩnh vực: DCF ở `DEX` và `Lending`, NVT ở `Layer 1`. Các tỷ lệ này là giả định của đề tài và chưa được kiểm định bằng dữ liệu lịch sử.

## Quy đổi giá hợp lý

Hệ thống gộp ba vốn hóa theo trọng số, trừ mức phạt pha loãng rồi chia cho cung lưu hành:

$$
V = w_{SS} V_{SS} + w_{NVT} V_{NVT} + w_{DCF} V_{DCF} \tag{x-3}
$$

$$
P = \frac{V \times (1 - p) \times 1000}{S} \tag{x-4}
$$

Trong đó $V$ là vốn hóa gộp (tỷ USD), $w$ là trọng số của từng mô hình, $p$ là hệ số phạt pha loãng (từ 0 đến 0,40), $S$ là cung lưu hành (triệu token) và $P$ là giá hợp lý (USD).

Với dữ liệu minh họa của `UNI`, $V = 0{,}35 \times 10{,}64 + 0{,}25 \times 9{,}42 + 0{,}40 \times 3{,}39 \approx 7{,}44$ tỷ USD. Mức phạt pha loãng 2,26% đưa vốn hóa về khoảng 7,27 tỷ USD. Chia cho 620 triệu token được giá hợp lý khoảng 11,72 USD.

Khi thiếu một trong ba mô hình, hệ thống không tính $V$ và $P$. Trường hợp `LINK` thiếu khối lượng giao dịch on-chain nên không có NVT, trong khi hai mô hình còn lại vẫn được hiển thị. Cách xử lý này tránh việc ngầm coi mô hình thiếu có giá trị bằng 0 hoặc tự phân bổ lại trọng số.

## Tài liệu tham khảo

[1] M. J. Gordon and E. Shapiro, "Capital equipment analysis: The required rate of profit," *Management Science*, vol. 3, no. 1, pp. 102–110, 1956, doi: 10.1287/mnsc.3.1.102.

[2] A. Damodaran, "Cost of equity and capital (US)," NYU Stern School of Business, Jan. 2026. [Online]. Available: https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/wacc.html. Accessed: Dec. 15, 2026.
