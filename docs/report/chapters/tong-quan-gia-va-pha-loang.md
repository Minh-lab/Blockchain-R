# Tổng quan giá và pha loãng

Chương này trình bày phân hệ tổng quan giá và đánh giá rủi ro pha loãng nguồn cung trong hệ thống Blockchain-R. Nội dung tập trung vào cơ chế xử lý chuỗi giá lịch sử 90 ngày ở lớp dữ liệu, mô hình định lượng hệ số phạt pha loãng dựa trên tỷ lệ định giá pha loãng hoàn toàn (fully diluted valuation, FDV) trên vốn hóa thị trường (market capitalization, Market Cap), cùng thiết kế giao diện trang tổng quan (`overview`). Phân hệ này tiếp nhận đầu ra từ lớp dữ liệu và bộ tính toán ba mô hình để chuyển hóa thành bốn thẻ chỉ số và biểu đồ giá trực quan cho người dùng cuối.

## Mục tiêu và vai trò của phân hệ tổng quan

Phân hệ tổng quan đóng vai trò điểm chạm chính khi người dùng tra cứu một tài sản mã hóa trên Blockchain-R. Thay vì chỉ hiển thị giá giao dịch hiện tại, trang tổng quan đối chiếu trực tiếp thị giá với giá hợp lý sau điều chỉnh pha loãng, đồng thời cho phép quan sát mức chênh lệch giá (`Spread`) và biến động giá theo ba khung thời gian ngắn hạn đến trung hạn. Cách tổ chức này giúp người dùng nhận diện nhanh hai câu hỏi cốt lõi: giá hiện tại đang cao hay thấp hơn giá trị ước tính, và mức độ rủi ro từ lượng token chưa mở khóa đang tác động ra sao đến kết quả định giá.

## Xử lý chuỗi thời gian giá 90 ngày

Để phục vụ biểu đồ diễn biến giá trên giao diện, lớp dữ liệu trong `app/data/provider.py` cung cấp mảng `history` gồm các cặp ngày và giá theo thứ tự thời gian tăng dần. Hệ thống hỗ trợ hai nhánh tạo chuỗi dữ liệu tương ứng với chế độ dữ liệu thực và chế độ minh họa nhằm bảo đảm biểu đồ luôn hoạt động ổn định trong cả điều kiện có mạng lẫn ngoại tuyến.

Ở chế độ dữ liệu thực, hàm `_normalize_market_chart` tiếp nhận chuỗi giá thô từ điểm cuối `/coins/{id}/market_chart` của CoinGecko API v3. Mỗi điểm thời gian dạng mili-giây được quy đổi về ngày theo chuẩn UTC (`YYYY-MM-DD`), loại bỏ các bản ghi không hợp lệ hoặc có giá không dương, gộp theo từng ngày để lấy mức giá đại diện, sắp xếp tăng dần và cắt lấy tối đa 90 ngày gần nhất. Khi nguồn ngoài không khả dụng hoặc trả về ít hơn 7 điểm dữ liệu hợp lệ, hàm `get_token_bundle` chuyển về hàm sinh chuỗi minh họa `illustrative_history`.

Ở chế độ minh họa, hàm `illustrative_history(symbol, price)` tạo cố định 90 điểm theo ngày kết thúc tại mốc `2026-12-04`, tương ứng giai đoạn từ `2026-09-06` đến `2026-12-04`. Thuật toán khởi tạo bộ sinh số giả ngẫu nhiên `random.Random(symbol)` kết hợp hai thành phần sóng sin và xu hướng tuyến tính nhẹ để tạo dao động xác định theo từng mã token, đồng thời cố định điểm cuối cùng (`days_ago == 0`) bằng đúng thị giá hiện tại làm tròn đến 2 chữ số thập phân. Cách thiết kế này bảo đảm chuỗi `history` luôn có đủ 90 phần tử tăng dần nghiêm ngặt về mặt thời gian và nhất quán giữa các lần gọi lại trên môi trường demo.

## Mô hình đánh giá rủi ro pha loãng nguồn cung

Trong kinh tế học token, vốn hóa thị trường phản ánh giá trị của lượng cung đang lưu hành tự do, trong khi định giá pha loãng hoàn toàn ước tính quy mô vốn hóa nếu toàn bộ nguồn cung tối đa được đưa vào lưu thông [CẦN NGUỒN]. Khi tỷ lệ giữa FDV và vốn hóa thị trường ở mức cao, phần lớn token còn nằm trong lịch trình mở khóa (vesting) hoặc quỹ phân bổ tương lai có thể tạo áp lực nguồn cung lên thị giá [CẦN NGUỒN]. Để phản ánh rủi ro này vào giá hợp lý, hệ thống tính hệ số phạt pha loãng trước khi chia vốn hóa gộp cho cung lưu hành.

### Công thức tỷ lệ pha loãng và hàm phạt tuyến tính

Hàm `evaluate` trong `app/valuation/engine.py` trước hết quy đổi vốn hóa thị trường hiện tại về đơn vị tỷ USD để đồng nhất với trường `fdv`, sau đó tính tỷ số pha loãng $R_{dil}$ theo biểu thức (x-1):

$$
R_{dil} = \frac{FDV}{P_{mkt} \times S / 1000} \tag{x-1}
$$

Trong đó $FDV$ là định giá pha loãng hoàn toàn (tỷ USD), $P_{mkt}$ là giá thị trường hiện tại (USD) và $S$ là cung lưu hành (triệu token), với điều kiện $P_{mkt} > 0$ và $S > 0$. Phép chia cho 1.000 quy đổi tích $P_{mkt} \times S$ từ triệu USD sang tỷ USD. Từ tỷ số $R_{dil}$, hệ thống tính hệ số phạt pha loãng $p$ theo hàm tuyến tính từng khúc có ngưỡng chặn trên như phương trình (x-2):

$$
p = \min\left(0{,}40,\ \max\left(0,\ \frac{R_{dil} - 1{,}5}{5}\right)\right) \tag{x-2}
$$

Trong đó $p$ là hệ số phạt dạng thập phân nằm trong đoạn $[0;\ 0{,}40]$ (tương ứng từ 0% đến 40%), ngưỡng $1{,}5$ là tỷ số tối đa không bị phạt theo giả định của đề tài [CẦN NGUỒN] và mẫu số $5$ đóng vai trò hệ số điều chỉnh độ dốc. Về mặt giải tích, hàm (x-2) chia thành ba miền hành vi rõ rệt:

- **Miền an toàn ($R_{dil} \le 1{,}5$):** Hàm trả về $p = 0$, tức không khấu trừ rủi ro pha loãng khi lượng cung chưa mở khóa không vượt quá 50% lượng cung đang lưu hành.
- **Miền tăng tuyến tính ($1{,}5 < R_{dil} < 3{,}5$):** Mức phạt tăng tuyến tính theo tỷ số với độ dốc $0{,}20$ cho mỗi đơn vị tăng thêm của $R_{dil}$ (tương ứng tăng 2 điểm phần trăm khi tỷ số tăng thêm 0,1 lần).
- **Miền chặn trần ($R_{dil} \ge 3{,}5$):** Mức phạt đạt giá trị cực đại $p = 0{,}40$, giới hạn mức chiết khấu tối đa ở 40% nhằm tránh làm suy giảm quá mức vốn hóa ước tính đối với các dự án có lịch phát hành kéo dài nhiều năm.

Hệ số $p$ sau đó được áp dụng trực tiếp vào vốn hóa gộp ba mô hình $V$ khi cả ba mô hình thành phần đều có giá trị hợp lệ để thu được vốn hóa sau điều chỉnh $V_{adj} = V \times (1 - p)$. Riêng trong trường hợp khuyết mô hình như `LINK` (thiếu khối lượng giao dịch trên chuỗi cho NVT), hệ thống vẫn tính và trả về giá trị $p$ trong JSON để người dùng theo dõi rủi ro pha loãng độc lập, trong khi giữ trống vốn hóa gộp và giá hợp lý.

### Đối chiếu ngưỡng lý thuyết và dữ liệu bốn token

Bảng x.1 tổng hợp giá trị hệ số phạt tại các mốc tỷ lệ minh họa cùng kết quả tính toán thực tế trên bộ dữ liệu mẫu bốn token của Blockchain-R.

Bảng x.1 Kết quả tính tỷ lệ FDV trên vốn hóa thị trường và hệ số phạt pha loãng

| Đối tượng / Kịch bản | Giá (USD) | Cung lưu hành (triệu) | Vốn hóa thị trường (tỷ USD) | FDV (tỷ USD) | Tỷ lệ `FDV / Market Cap` | Hệ số phạt `penalty` |
|---|---:|---:|---:|---:|---:|---:|
| Ngưỡng biên dưới (minh họa) | 10,00 | 100 | 1,00 | 1,50 | 1,50 lần | 0,0% |
| Miền tuyến tính (minh họa) | 10,00 | 100 | 1,00 | 2,50 | 2,50 lần | 20,0% |
| Ngưỡng chặn trần (minh họa) | 10,00 | 100 | 1,00 | 3,50 | 3,50 lần | 40,0% |
| Vượt ngưỡng trần (minh họa) | 10,00 | 100 | 1,00 | 5,00 | 5,00 lần | 40,0% |
| `UNI` (Uniswap) | 14,25 | 620 | 8,84 | 14,25 | 1,61 lần | 2,3% |
| `AAVE` (Aave) | 185,40 | 15 | 2,78 | 2,97 | 1,07 lần | 0,0% |
| `ETH` (Ethereum) | 3.280,00 | 120 | 393,60 | 393,60 | 1,00 lần | 0,0% |
| `LINK` (Chainlink) | 16,90 | 650 | 10,99 | 16,90 | 1,54 lần | 0,8% |

Số liệu trong Bảng x.1 cho thấy ở bộ dữ liệu minh họa, `AAVE` (1,07 lần) và `ETH` (1,00 lần) có tỷ lệ `FDV / Market Cap` dưới ngưỡng 1,5 nên không chịu mức phạt pha loãng (`0,0%`). Ngược lại, `UNI` (xấp xỉ 1,61 lần, hệ số phạt chính xác khoảng `2,26%`) và `LINK` (xấp xỉ 1,54 lần, hệ số phạt chính xác khoảng `0,77%`) vượt nhẹ ngưỡng 1,5 nên chịu mức chiết khấu lần lượt là `2,3%` và `0,8%` khi hiển thị làm tròn một chữ số thập phân. Qua rà soát mã nguồn `app/valuation/engine.py`, hàm `evaluate` hiện chưa kiểm tra điều kiện $P_{mkt} \le 0$ hoặc $S \le 0$ trước khi thực hiện phép chia ở phương trình (x-1); việc bổ sung điều kiện rào chắn mẫu số dương là cần thiết để ngăn ngoại lệ `ZeroDivisionError` nếu dữ liệu đầu vào bị lỗi.

## Thiết kế giao diện trực quan hóa trên trang tổng quan

Giao diện người dùng tại `frontend/src/main.jsx` tổ chức trang `overview` theo luồng đọc từ trên xuống gồm hàng bốn thẻ chỉ số chính (`metrics`), khối thông báo trạng thái khi khuyết dữ liệu và biểu đồ diễn biến giá (`History`). Mọi số liệu được định dạng thống nhất qua hàm `fmt` theo chuẩn `vi-VN` (dùng dấu phẩy thập phân và dấu chấm phân cách hàng nghìn).

### Bố cục bốn thẻ chỉ số và xử lý khuyết dữ liệu

Khối `metrics` chuyển đổi phản hồi JSON từ `GET /api/tokens/{symbol}` thành bốn thẻ chỉ số tóm tắt, với quy tắc hiển thị và xử lý ngoại lệ được tổng hợp trong Bảng x.2.

Bảng x.2 Đặc tả hiển thị bốn thẻ chỉ số trên trang tổng quan

| Thẻ chỉ số | Trường nguồn | Định dạng hiển thị | Xử lý khi thiếu dữ liệu (`null`) | Thông tin bổ trợ |
|---|---|---|---|---|
| Giá thị trường | `price` | 2 chữ số thập phân + `USD` | Hiển thị `—` | `Giá mỗi <symbol>` |
| Giá hợp lý | `fair` | 2 chữ số thập phân + `USD` | Hiển thị `—` | `Sau điều chỉnh pha loãng` |
| Chênh lệch giá | `spread` | Kèm dấu `+` nếu dương, 1 chữ số thập phân + `%` | Hiển thị `—` | Nhãn 4 ngưỡng hoặc `Chưa đủ dữ liệu` |
| Hệ số pha loãng | `penalty`, `fdv`, `price`, `supply` | `penalty × 100`, 1 chữ số thập phân + `%` | — | `FDV gấp <tỷ lệ> lần vốn hóa thị trường` |

Cách trình bày trong Bảng x.2 bảo đảm sự phân tách rõ giữa dữ liệu có sẵn và dữ liệu bị khuyết. Khi `data.fair == null` như trường hợp `LINK`, giao diện không tự suy diễn giá gộp mà hiển thị ký tự `—` trên cả hai thẻ *Giá hợp lý* và *Chênh lệch giá*, đồng thời xuất hiện khung thông báo trạng thái `role="status"` giải thích nguyên nhân thiếu khối lượng giao dịch trên chuỗi để tính NVT. Ngoài ra, qua rà soát dòng 407 của `frontend/src/main.jsx`, phép chia tính tỷ lệ phụ trên thẻ *Hệ số pha loãng* cũng cần được bổ sung điều kiện kiểm tra `(data.price * data.supply) > 0` nhằm đồng bộ với phần phòng vệ ở máy chủ.

### Biểu đồ chuỗi giá lịch sử và đường tham chiếu giá hợp lý

Thành phần `History` sử dụng thư viện Recharts (`ResponsiveContainer`, `AreaChart`, `Area`, `ReferenceLine`) để trực quan hóa chuỗi `data.history`. Người dùng có thể chuyển đổi qua lại giữa ba cửa sổ thời gian `7 ngày`, `30 ngày` (mặc định) và `90 ngày`; giao diện cắt lấy $n$ phần tử cuối thông qua biểu thức `data.history.slice(-days)` và cập nhật thuộc tính `aria-pressed` cho nút đang chọn.

Nhằm đối chiếu trực tiếp biến động thị giá với mức định giá nội tại, biểu đồ hiển thị thêm đường tham chiếu ngang dạng nét đứt (`ReferenceLine`) tại tung độ `y={data.fair}` cùng mục chú giải *Giá hợp lý hiện tại*. Cơ chế hiển thị có điều kiện `data.fair != null` tự động ẩn cả đường tham chiếu lẫn mục chú giải tương ứng khi token thiếu đầu vào định giá tổng hợp, giữ cho biểu đồ chỉ còn đường thị giá và tránh gây hiểu nhầm cho người xem.

## Kết quả kiểm thử và tích hợp hệ thống

Để kiểm chứng phân hệ *Tổng quan giá & Pha loãng*, nhóm thực hiện đã xây dựng bộ kiểm thử tự động [tests/test_overview_and_dilution.py](../../../tests/test_overview_and_dilution.py) bằng khung `pytest`, bao phủ cả kiểm thử đơn vị cho `app/data/provider.py` và `app/valuation/engine.py` lẫn kiểm thử tích hợp API qua `TestClient` của FastAPI. Khi chạy thực tế bằng lệnh `python -m pytest tests/test_overview_and_dilution.py -v` trên môi trường Python cục bộ ở chế độ `demo`, toàn bộ 25 trường hợp kiểm thử đều đạt kết quả `PASSED` (chi tiết gồm 8 kiểm thử cho chuỗi lịch sử giá 90 ngày và cắt lát 7/30/90 ngày, 13 kiểm thử cho công thức phạt pha loãng và phân vùng tương đương/biên, cùng 4 kiểm thử tích hợp hợp đồng JSON cho `UNI`, `AAVE`, `ETH`, `LINK`).

Đối với các trường hợp biên `price == 0` hoặc `supply == 0`, bộ kiểm thử hiện ghi nhận đúng hành vi hiện tại của `app/valuation/engine.py` là phát sinh `ZeroDivisionError` như đã phân tích ở phần trước để làm cơ sở đối chiếu khi vá lỗi. Việc dựng container bằng Docker Compose và kiểm thử giao diện trực quan trên trình duyệt cho cả bốn token ở màn hình rộng và màn hình hẹp được đưa vào danh mục nghiệm thu thực địa tại tài liệu nhiệm vụ của thành viên để thực hiện ở bước ghép nối toàn hệ thống.
