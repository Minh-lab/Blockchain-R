# Trọng số lĩnh vực, chỉ số chênh lệch giá và danh sách theo dõi

Chương này trình bày phân hệ tổng hợp trọng số theo lĩnh vực, phân tích chỉ số chênh lệch giá (`Spread`), xử lý cảnh báo khi thiếu dữ liệu đầu vào và quản lý danh sách theo dõi trên hệ thống Blockchain-R. Nội dung tập trung vào cơ sở phân bổ ma trận trọng số cho bốn nhóm lĩnh vực tài sản mã hóa, công thức cùng bốn ngưỡng phân loại của `Spread`, cơ chế đồng bộ hiển thị khi khuyết mô hình định giá theo lưu lượng mạng (`NVT`), và thiết kế lưu trữ danh sách theo dõi phía trình duyệt (`localStorage`). Phân hệ này tiếp nhận kết quả từ lớp dữ liệu và ba mô hình định lượng để hoàn thiện lớp diễn giải đầu ra cho người dùng cuối.

## Ma trận trọng số theo lĩnh vực

Thị trường tài sản mã hóa bao gồm nhiều loại giao thức có cơ chế tạo giá trị khác nhau, nên việc áp dụng một bộ trọng số đồng nhất cho mọi token dễ làm sai lệch kết quả định giá. Trong Blockchain-R, cấu hình ma trận trọng số `WEIGHTS` tại `app/valuation/engine.py` phân loại bốn token đại diện vào bốn lĩnh vực và phân bổ tỷ trọng cho ba mô hình thành phần gồm định giá so sánh ngành (`So sánh ngành`), giá trị mạng trên khối lượng giao dịch (Network Value to Transactions, NVT) và chiết khấu dòng tiền (Discounted Cash Flow, DCF). Mỗi hàng trọng số phải thỏa mãn điều kiện chuẩn hóa như phương trình (x-1):

$$
w_{rel} + w_{nvt} + w_{dcf} = 1{,}0, \quad w_{rel}, w_{nvt}, w_{dcf} > 0 \tag{x-1}
$$

Trong đó $w_{rel}$, $w_{nvt}$ và $w_{dcf}$ lần lượt là tỷ trọng của mô hình so sánh ngành, mô hình NVT và mô hình DCF. Khi cả ba mô hình đều trả về vốn hóa ước tính hợp lệ (tỷ USD), hệ thống ghép cặp trực tiếp thứ tự khóa của `models` với bộ ba trọng số tương ứng của `Token.sector` để tính vốn hóa gộp trước điều chỉnh pha loãng. Bảng x.1 tổng hợp cấu hình ma trận trọng số hiện đang áp dụng trong mã nguồn và cơ sở phân bổ theo tài liệu nội bộ của đề tài.

Bảng x.1 Cấu hình ma trận trọng số theo bốn lĩnh vực trong Blockchain-R

| Lĩnh vực (`sector`) | So sánh ngành ($w_{rel}$) | NVT ($w_{nvt}$) | DCF ($w_{dcf}$) | Tổng | Token đại diện và cơ sở phân bổ |
|---|---:|---:|---:|---:|---|
| `DEX` | 35% | 25% | 40% | 100% | `UNI`; doanh thu phí giao dịch trực tiếp giúp DCF giữ tỷ trọng cao nhất |
| `Lending` | 35% | 20% | 45% | 100% | `AAVE`; dòng thu lãi vay ổn định và tài sản ký quỹ lớn nên ưu tiên DCF |
| `Layer 1` | 20% | 60% | 20% | 100% | `ETH`; giá trị mạng nền tảng gắn chặt với lưu lượng thanh toán trên chuỗi (NVT) |
| `Oracle / Infra` | 40% | 40% | 20% | 100% | `LINK`; chia đều giữa so sánh ngành và hoạt động mạng lưới phục vụ hệ sinh thái |

Cấu hình trong Bảng x.1 phản ánh hai nguyên tắc thiết kế của đề tài. Thứ nhất, các nhóm giao thức tài chính phi tập trung tạo dòng thu trực tiếp (`DEX` và `Lending`) đặt trọng tâm vào mô hình DCF (40% đến 45%) kết hợp so sánh ngành (35%), trong khi nhóm mạng lưới nền tảng (`Layer 1`) ưu tiên NVT ở mức 60%. Thứ hai, tên trường `sector` của mỗi token trong `app/data/demo.py` phải khớp chính xác với khóa của `WEIGHTS`, tránh lỗi ánh xạ khi máy chủ FastAPI tổng hợp phản hồi JSON. Cần lưu ý rằng các mức tỷ trọng này là cấu hình giả định của đề tài [CẦN NGUỒN] và chưa trải qua bước hiệu chỉnh hồi quy trên tập dữ liệu lịch sử diện rộng.

### Trình bày ma trận trọng số trên giao diện

Trên giao diện React (`frontend/src/main.jsx`), ma trận trọng số được hiển thị đồng nhất tại hai vị trí: thẻ *Trọng số ngành* trong phần chi tiết của trang *Tổng quan* (`tab === "sectors"`) và trang độc lập *So sánh ngành* trên thanh điều hướng (`page === "sectors"`). Cả hai vị trí dùng chung thành phần `Details` đọc trực tiếp đối tượng `data.weights` do API `/api/tokens/{symbol}` trả về, trình bày bốn cột gồm *Lĩnh vực*, *So sánh ngành*, *NVT* và *DCF* với tỷ lệ phần trăm làm tròn đến số nguyên theo chuẩn `vi-VN`. Việc đọc trực tiếp từ phản hồi máy chủ giúp giao diện không phải sao chép cứng bảng trọng số và luôn đồng bộ khi cấu hình phía Python thay đổi.

## Chỉ số chênh lệch giá và quy tắc phân loại bốn ngưỡng

Sau khi hệ thống thu được giá hợp lý sau điều chỉnh pha loãng $P_{fair}$ (USD), hàm `evaluate` trong `app/valuation/engine.py` đối chiếu trực tiếp mức giá này với giá thị trường hiện tại $P_{mkt}$ (USD) thông qua chỉ số chênh lệch giá (`Spread`). Phương trình (x-2) biểu diễn công thức tính `Spread` theo phần trăm:

$$
Spread\ (\%) = \frac{P_{mkt} - P_{fair}}{P_{fair}} \times 100 = \left(\frac{P_{mkt}}{P_{fair}} - 1\right) \times 100 \tag{x-2}
$$

Trong đó $P_{mkt}$ và $P_{fair}$ cùng tính bằng USD, với điều kiện $P_{fair} > 0$. Giá trị `Spread` dương cho biết giá thị trường đang cao hơn giá hợp lý ước tính của mô hình, còn giá trị âm cho biết giá thị trường đang thấp hơn giá hợp lý ước tính. Trong mã nguồn giao diện (`frontend/src/main.jsx`), phép so sánh ngưỡng được thực hiện trực tiếp trên giá trị `spread` gốc trước khi làm tròn hiển thị một chữ số thập phân nhằm tránh sai lệch phân loại tại các điểm biên.

Tài liệu nội bộ của đề tài phân chia `Spread` thành bốn khoảng ngưỡng và gắn kèm nhãn khuyến nghị giao dịch. Tuy nhiên, để giữ đúng bản chất học thuật và tránh diễn giải đầu ra của mô hình như lời khuyên tài chính, giao diện Blockchain-R sử dụng hệ thống bốn nhãn trung tính mô tả vị trí tương đối giữa thị giá và vùng giá ước tính. Bảng x.2 trình bày chi tiết từng khoảng ngưỡng, điều kiện đầu mút và nhãn hiển thị thực tế.

Bảng x.2 Quy tắc phân loại bốn ngưỡng của chỉ số chênh lệch giá (`Spread`)

| Khoảng giá trị `Spread` | Điều kiện toán học | Nhãn hiển thị trên giao diện | Diễn giải đầu ra mô hình |
|---|---|---|---|
| Vùng thấp | $Spread < -20\%$ | Thấp hơn vùng giá ước tính | Thị giá thấp hơn mức ước tính trên 20% |
| Vùng cân bằng | $-20\% \le Spread \le +20\%$ | Trong vùng giá ước tính | Thị giá nằm trong biên độ $\pm 20\%$ quanh giá hợp lý |
| Vùng cao | $+20\% < Spread \le +50\%$ | Cao hơn vùng giá ước tính | Thị giá vượt giá hợp lý từ trên 20% đến 50% |
| Vùng rất cao | $Spread > +50\%$ | Cao hơn nhiều so với vùng ước tính | Thị giá vượt xa giá hợp lý trên 50% |
| Khuyết dữ liệu | `fair == null` hoặc `spread == null` | Chưa đủ dữ liệu | Không tính gộp và không gắn nhãn phân loại |

Quy tắc đầu mút trong Bảng x.2 được cài đặt chặt chẽ bằng chuỗi điều kiện `spread > 50`, `spread > 20` và `spread < -20`. Do đó, các mốc biên chính xác gồm `−20%` và `+20%` thuộc về *Trong vùng giá ước tính*, còn mốc `+50%` thuộc về *Cao hơn vùng giá ước tính*, trong khi `−20,01%`, `+20,01%` và `+50,01%` chuyển sang vùng liền kề tương ứng. Nhãn phân loại chỉ phản ánh kết quả toán học từ các giả định hiện tại của mô hình, không cấu thành khuyến nghị mua hoặc bán tài sản.

## Xử lý thiếu dữ liệu NVT và đồng bộ hiển thị

Một yêu cầu cốt lõi của hợp đồng JSON là không suy diễn giá hợp lý gộp khi thiếu mô hình thành phần bắt buộc. Ở lớp định giá `app/valuation/engine.py`, khi khối lượng giao dịch trên chuỗi (`volume`) bị khuyết hoặc không dương như trường hợp `LINK`, mô hình `NVT` trả về `None`, kéo theo `total`, `adjusted`, `fair` và `spread` đồng loạt mang giá trị `None` (`null` trong JSON), trong khi kết quả của *So sánh ngành* và *DCF* vẫn được giữ nguyên.

Ở lớp giao diện `frontend/src/main.jsx`, hai lớp phòng vệ đã được bổ sung nhằm bảo đảm tính nhất quán ngay cả khi phản hồi API thiếu bất đối xứng giữa `fair` và `spread`:

1. **Ràng buộc đồng bộ giữa `fair` và `spread`:** Giao diện định nghĩa `const spread = data?.fair == null ? null : data.spread;`. Khi `fair` bị khuyết, thẻ *Giá hợp lý* hiển thị ký tự `—` kèm ghi chú *Chưa đủ dữ liệu*, đồng thời thẻ *Chênh lệch giá* bắt buộc hiển thị `—` và *Chưa đủ dữ liệu* thay vì sử dụng một giá trị `spread` rời rạc.
2. **Điều kiện bật cảnh báo thiếu `NVT`:** Thông báo trạng thái (`role="status"`, lớp `notice`) với nội dung *"Thiếu khối lượng on-chain để tính NVT. Giá hợp lý và Spread chưa có."* được ràng buộc trực tiếp theo điều kiện `data.models.NVT == null`. Cách tách điều kiện này giúp cảnh báo phản ánh đúng nguyên nhân khuyết khối lượng trên chuỗi thay vì gộp chung mọi lý do thiếu `fair`.

## Thiết kế danh sách theo dõi trên trình duyệt

Chức năng *Danh sách theo dõi* cho phép người dùng đánh dấu các token quan tâm để mở lại nhanh mà không yêu cầu đăng nhập hay lưu trữ cơ sở dữ liệu phía máy chủ. Trạng thái theo dõi được quản lý bằng biến `watch` trong `frontend/src/main.jsx` và đồng bộ với bộ nhớ cục bộ của trình duyệt (`localStorage`) dưới khóa cố định `"br-watch"`, lưu dạng mảng JSON các ký hiệu token (ví dụ `["UNI", "LINK"]`).

Khi khởi tạo ứng dụng, hàm đọc `localStorage.getItem("br-watch")` được bọc trong khối `try/catch` kết hợp kiểm tra `Array.isArray(w)` để phòng ngừa ngoại lệ nếu dữ liệu trình duyệt bị hỏng hoặc bị chặn quyền lưu trữ. Người dùng có thể bấm nút *Theo dõi* (chuyển sang trạng thái *Đang theo dõi* kèm thuộc tính hỗ trợ tiếp cận `aria-pressed`) ngay tại vùng tiêu đề của bất kỳ token nào; hàm `toggleWatch` cập nhật tức thời cả trạng thái React lẫn `localStorage`. Khi mở trang *Danh sách theo dõi* (`page === "watch"`), hệ thống lọc danh mục `tokens` theo mảng `watch` để hiển thị các hàng tương tác; bấm vào một token sẽ chọn token đó, đóng thanh bên nếu đang ở màn hình hẹp (`<= 760 px`) và chuyển trực tiếp về trang *Tổng quan*. Nếu danh sách rỗng, giao diện hiển thị dòng hướng dẫn thao tác chọn nút *Theo dõi*.

## Kết quả kiểm thử tự động và nghiệm thu thực tế

Để kiểm chứng đồng bộ giữa mã nguồn Python, hợp đồng API và quy tắc giao diện React, phân hệ đã được kiểm tra qua cả kiểm thử tự động và nghiệm thu trên môi trường Docker Compose. Về kiểm thử tự động, tệp [tests/test_sectors_spread_and_watchlist.py](../../../tests/test_sectors_spread_and_watchlist.py) sử dụng thư viện chuẩn `unittest` gồm 10 nhóm kiểm thử bao phủ: giá trị và tổng 100% của bốn hàng trọng số trong `WEIGHTS`, ánh xạ đủ bốn lĩnh vực từ `TOKENS`, thứ tự khóa mô hình, công thức `Spread` trên bộ dữ liệu mẫu, 11 mốc kiểm tra biên và ngoại lệ `null` cho hàm phân loại bốn ngưỡng, bốn token tổng hợp trải đều bốn vùng `Spread`, hợp đồng `GET /api/tokens/{symbol}` (gồm `LINK` thiếu `NVT`) và rà soát các ràng buộc chuỗi nguồn trong `frontend/src/main.jsx`. Khi thực thi bằng `python3 -m unittest discover -s tests -p "test_sectors_spread_and_watchlist.py" -v`, toàn bộ 10/10 kiểm thử đều đạt kết quả `OK`.

Về nghiệm thu thực tế trên trình duyệt, ứng dụng được khởi chạy qua Docker Compose tại `http://localhost:8501` và kiểm tra trên hai bối cảnh dữ liệu. Ở đợt kiểm tra ngày `06/12/2026` với bộ dữ liệu minh họa, kết quả bốn token khớp chính xác giữa tính toán độc lập, phản hồi API và hiển thị giao diện, đồng thời đã kiểm chứng trực tiếp bảy mốc biên `−20,01%`, `−20%`, `0%`, `+20%`, `+20,01%`, `+50%` và `+50,01%`, hai trường hợp thiếu một vế `fair`/`spread` và luồng thêm, tải lại trang (`F5`), chuyển trang, bỏ theo dõi trên màn hình di động `390 × 844`. Bảng x.3 tóm tắt kết quả đối chiếu của bốn token trên bộ dữ liệu minh họa.

Bảng x.3 Kết quả nghiệm thu chỉ số chênh lệch giá và phân loại trên bộ dữ liệu minh họa

| Token | Lĩnh vực | Thị giá (USD) | Giá hợp lý (USD) | `Spread` | Nhãn quan sát trên giao diện | Kết quả |
|---|---|---:|---:|---:|---|---|
| `UNI` | `DEX` | 14,25 | 11,72 | +21,6% | Cao hơn vùng giá ước tính | Đạt |
| `AAVE` | `Lending` | 185,40 | 178,37 | +3,9% | Trong vùng giá ước tính | Đạt |
| `ETH` | `Layer 1` | 3.280,00 | 2.310,27 | +42,0% | Cao hơn vùng giá ước tính | Đạt |
| `LINK` | `Oracle / Infra` | 16,90 | — | — | Chưa đủ dữ liệu | Đạt; giữ hai mô hình còn lại |

Tiếp đó, sau khi hệ thống tích hợp lớp dữ liệu trực tiếp từ CoinGecko và DeFiLlama, đợt kiểm tra ngày `16/12/2026` trên cùng môi trường Docker xác nhận trang *Tổng quan*, *So sánh ngành* và *Danh sách theo dõi* vận hành ổn định với dữ liệu thị trường trực tiếp (chẳng hạn với `UNI` tại thời điểm kiểm tra, thị giá `3,92 USD` so với giá hợp lý `5,12 USD` cho `Spread = −23,5%`, hiển thị đúng nhãn *Thấp hơn vùng giá ước tính*). Giới hạn hiện tại của phân hệ là danh sách theo dõi chỉ lưu cục bộ trên từng trình duyệt (`localStorage`) và ma trận trọng số ngành vẫn giữ cấu hình tĩnh theo bốn lĩnh vực đã định sẵn; việc hỗ trợ đồng bộ danh sách theo dõi qua tài khoản hoặc cho phép người dùng tự kiểm thử độ nhạy trọng số là hướng mở rộng có thể xem xét ở giai đoạn sau.
