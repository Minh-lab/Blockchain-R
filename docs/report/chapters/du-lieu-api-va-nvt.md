# Dữ liệu token, giao diện lập trình ứng dụng và mô hình NVT

Chương này trình bày lớp dữ liệu, giao diện lập trình ứng dụng (Application Programming Interface, API) và mô hình định giá theo lưu lượng mạng của hệ thống Blockchain-R. Nội dung tập trung vào quy chuẩn dữ liệu đầu vào cho bốn token đại diện, cơ chế thu thập dữ liệu thị trường kèm bộ đệm cục bộ, hợp đồng JSON giữa máy chủ và giao diện, cũng như cách tính và xử lý điều kiện biên của mô hình giá trị mạng trên khối lượng giao dịch (Network Value to Transactions, NVT). Kết quả đầu ra của mô hình NVT cùng tập dữ liệu chuẩn hóa là đầu vào trực tiếp cho chương mô hình định giá và quy đổi giá hợp lý.

## Tổ chức và chuẩn hóa dữ liệu đầu vào

Để các mô hình định lượng hoạt động trên cùng một mặt bằng đơn vị, lớp dữ liệu định nghĩa thực thể `Token` trong `app/data/demo.py` với chín thuộc tính gồm tên dự án (`name`), lĩnh vực (`sector`), giá thị trường (`price`), cung lưu hành (`supply`), định giá pha loãng hoàn toàn (fully diluted valuation, FDV), khối lượng giao dịch trên chuỗi mỗi ngày (`volume`), doanh thu giao thức theo năm (`revenue`), bội số giá trên doanh thu trung vị ngành (`ps`) và tổng giá trị khóa (total value locked, TVL). Hệ thống thống nhất sử dụng đơn vị USD cho giá token, triệu đơn vị cho cung lưu hành, triệu USD cho doanh thu năm và khối lượng giao dịch trên chuỗi, và tỷ USD cho FDV cùng TVL. Bảng x.1 tổng hợp bộ dữ liệu minh họa được lưu cố định trong mã nguồn làm cơ sở kiểm thử và dự phòng khi không có kết nối mạng.

Bảng x.1 Bộ dữ liệu minh họa của bốn token trong Blockchain-R

| Ký hiệu | Lĩnh vực | Giá (USD) | Cung lưu hành (triệu) | FDV (tỷ USD) | Giao dịch trên chuỗi/ngày (triệu USD) | Doanh thu năm (triệu USD) | P/S ngành | TVL (tỷ USD) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `UNI` | `DEX` | 14,25 | 620 | 14,25 | 157 | 560 | 19 | 4,7 |
| `AAVE` | `Lending` | 185,40 | 15 | 2,97 | 65 | 210 | 18 | 12,8 |
| `ETH` | `Layer 1` | 3.280,00 | 120 | 393,60 | 6.700 | 6.200 | 23 | 52,6 |
| `LINK` | `Oracle / Infra` | 16,90 | 650 | 16,90 | Thiếu dữ liệu | 390 | 21 | Thiếu dữ liệu |

Điểm cần lưu ý trong Bảng x.1 là sự phân biệt giữa khối lượng giao dịch trên chuỗi (on-chain volume) với khối lượng khớp lệnh trên sàn giao dịch tập trung. Khối lượng trên chuỗi phản ánh giá trị chuyển giao thực tế được ghi nhận trên sổ cái blockchain và là đầu vào trực tiếp của mô hình NVT. Riêng `LINK` đại diện cho nhóm hạ tầng dữ liệu (oracle), hiện để trống trường `volume` và `tvl` bằng giá trị `None` thay vì gán bằng 0 để minh họa cơ chế xử lý minh bạch khi khuyết đầu vào. Ngoài ra, tên trường `sector` của mỗi token bắt buộc khớp chính xác với bốn khóa lĩnh vực trong ma trận trọng số của hệ thống.

### Thu thập dữ liệu thị trường và bộ đệm cục bộ

Bên cạnh bộ dữ liệu minh họa cố định, lớp dữ liệu đã được mở rộng bằng hai thành phần `MarketDataProvider` (`app/data/provider.py`) và `LocalFileCache` (`app/data/cache.py`) nhằm thu thập dữ liệu thị trường thực từ các nguồn công khai không yêu cầu khóa truy cập. Cụ thể, hệ thống truy vấn CoinGecko API v3 để lấy thị giá, cung lưu hành, FDV (gộp một yêu cầu chung cho cả bốn token qua điểm cuối `/coins/markets`) và chuỗi lịch sử giá 90 ngày (`/coins/{id}/market_chart`). Đồng thời, hệ thống truy vấn DeFiLlama API để lấy TVL giao thức (`/tvl/{slug}`) hoặc TVL mạng nền tảng (`/v2/chains`) và doanh thu giao thức quy đổi theo năm từ tổng doanh thu 30 ngày gần nhất nhân 12 (`/summary/fees/{slug}`). Khối lượng giao dịch trên chuỗi dùng cho NVT hiện là giá trị giả định của đề tài.

Do các nguồn dữ liệu công khai áp đặt giới hạn tần suất truy vấn (rate limit), hệ thống vận hành cơ chế bộ đệm tệp cục bộ với thời gian sống của bản đệm (time-to-live, TTL) mặc định là 1.800 giây (30 phút). Luồng nạp dữ liệu cho mỗi yêu cầu tuân theo thứ tự ưu tiên gồm bốn mức dự phòng:

1. Đọc bản đệm còn hiệu lực trong 1.800 giây (`data_status = "cache"`, hoặc `"partial"` nếu bản đệm trước đó bị khuyết nguồn) khi người dùng không yêu cầu làm mới cưỡng bức.
2. Truy vấn trực tiếp CoinGecko và DeFiLlama, quy đổi đơn vị về chuẩn `Token`, lưu nguyên tử xuống tệp đệm và trả về trạng thái trực tiếp (`data_status = "live"`) khi lấy đủ các trường từ nguồn ngoài.
3. Khi một hoặc nhiều nguồn ngoài lỗi hoặc trả lỗi giới hạn truy vấn (`HTTP 429`), hệ thống ưu tiên tái sử dụng bản đệm cũ có đủ dữ liệu thật gần nhất (`data_status = "stale_cache"`) và không ghi đè số mẫu lên bản đệm thật. Nếu không có bản đệm đủ dữ liệu thật mà chỉ lỗi một phần, hệ thống bù các trường thiếu bằng số mẫu và gắn trạng thái `partial`.
4. Khi toàn bộ nguồn ngoài không phản hồi và không có bản đệm, hoặc hệ thống chạy ở chế độ ngoại tuyến (`BLOCKCHAIN_R_DATA_MODE=demo`), hệ thống quay về bộ dữ liệu minh họa trong `app/data/demo.py` (`data_status = "demo"`).

Cơ chế này giúp triệt tiêu phần lớn lỗi `HTTP 429` khi người dùng chuyển đổi liên tục giữa các token, đồng thời ghi nhận rõ nguồn của từng chỉ số (`sources`) và thời điểm cập nhật (`updated_at`) để đối chiếu trên giao diện.

## Thiết kế giao diện lập trình ứng dụng và hợp đồng JSON

Máy chủ FastAPI trong `app/api.py` đóng vai trò cổng giao tiếp duy nhất giữa bộ xử lý định giá Python và giao diện React. Máy chủ đồng thời phục vụ tệp tĩnh của giao diện đã đóng gói tại đường dẫn gốc `/` và cung cấp tài liệu thử nghiệm tương tác Swagger UI tại `/api/docs`. Bảng x.2 tóm tắt ba điểm cuối thống nhất của hệ thống.

Bảng x.2 Danh sách điểm cuối của máy chủ FastAPI trong Blockchain-R

| Phương thức và đường dẫn | Tham số | Phản hồi hợp lệ (`HTTP 200`) | Xử lý lỗi / ghi chú |
|---|---|---|---|
| `GET /api/health` | Không có | `{"status": "ok"}` | Phục vụ kiểm tra tình trạng sống (`HEALTHCHECK`) của Docker |
| `GET /api/tokens` | Không có | Mảng đối tượng gồm `symbol`, `name`, `sector` | Trả danh mục bốn token chuẩn hóa của hệ thống |
| `GET /api/tokens/{symbol}` | `symbol` (đường dẫn), `refresh` (tùy chọn, mặc định `false`) | Đối tượng JSON gồm đầu vào, kết quả ba mô hình, giá hợp lý, `Spread`, trọng số, lịch sử 90 ngày và siêu dữ liệu nguồn | Không phân biệt chữ hoa hoặc chữ thường ở `symbol`; trả `HTTP 404` với `{"detail": "Không tìm thấy token"}` khi mã không tồn tại |

Hợp đồng JSON của điểm cuối `GET /api/tokens/{symbol}` quy định chặt chẽ nguyên tắc biểu diễn dữ liệu thiếu bằng giá trị `null`. Hệ thống không tự động thay `null` bằng 0 cho các trường `volume` hoặc `tvl`. Khi một mô hình thành phần không tính được do thiếu đầu vào (như `models["NVT"]` của `LINK` trả `null`), máy chủ giữ nguyên kết quả của các mô hình còn lại (`So sánh ngành` và `DCF`) và bắt buộc đặt `total`, `adjusted`, `fair`, `spread` thành `null`. Các trường mở rộng như `data_status`, `updated_at` và `sources` được bổ sung theo hướng tương thích ngược để không phá vỡ cấu trúc chung của cả nhóm.

### Hiển thị bảng dữ liệu đầu vào và trạng thái giao diện

Trên giao diện React (`frontend/src/main.jsx`), lớp dữ liệu được thể hiện trực tiếp qua trang và thẻ *Dữ liệu đầu vào* (`inputs`). Bảng hiển thị bảy chỉ số cốt lõi gồm cung lưu hành, doanh thu giao thức mỗi năm, giao dịch trên chuỗi mỗi ngày, tổng giá trị khóa, FDV, vốn hóa trước điều chỉnh và vốn hóa sau điều chỉnh, đi kèm đơn vị đo và cột nguồn dữ liệu tương ứng. Số liệu tuân theo chuẩn định dạng `vi-VN`; trường `volume` và `tvl` mang giá trị `null` được hiển thị thành chuỗi `Thiếu dữ liệu`, còn vốn hóa tổng hợp chưa tính được hiển thị bằng ký tự `—`. Phía trên bảng đặt thanh trạng thái thể hiện chế độ dữ liệu hiện tại, thời điểm cập nhật gần nhất và nút *Làm mới dữ liệu* gửi tham số `?refresh=true` tới máy chủ.

Bên cạnh trạng thái có dữ liệu, giao diện kiểm soát tường minh hai trạng thái biên nhằm bảo đảm trải nghiệm tra cứu rõ ràng. Khi trình duyệt đang chờ phản hồi từ `/api/tokens` và `/api/tokens/{symbol}`, màn hình hiển thị thông báo `Đang tải dữ liệu…` (`role="status"`). Khi mất kết nối tới máy chủ hoặc máy chủ trả mã lỗi HTTP, hàm `read` bắt ngoại lệ mạng, phân biệt với thao tác hủy yêu cầu khi chuyển nhanh token (`AbortError`), và hiển thị khung cảnh báo tiếng Việt (`role="alert"`) kèm nút *Thử lại* cho phép gửi lại yêu cầu trực tiếp.

## Mô hình giá trị mạng trên khối lượng giao dịch

Mô hình NVT (Network Value to Transactions) đo lường mối quan hệ giữa quy mô vốn hóa của một mạng lưới blockchain với giá trị giao dịch thực tế diễn ra trên chuỗi. Trong phân tích định lượng tài sản mã hóa, tỷ số NVT đóng vai trò tương tự bội số định giá theo mức độ sử dụng hạ tầng thanh toán. Tài liệu nội bộ của đề tài định nghĩa tỷ số NVT cơ bản và biến thể khử nhiễu NVT Signal bằng đường trung bình động 90 ngày (`MA90`) theo hai công thức sau [CẦN NGUỒN]:

$$
NVT = \frac{Market\_Cap}{V_{onchain}} \tag{x-1}
$$

$$
NVT_{Signal} = \frac{Market\_Cap}{MA_{90}(V_{onchain})} \tag{x-2}
$$

Trong đó $Market\_Cap$ là vốn hóa thị trường (tỷ USD) và $V_{onchain}$ là giá trị giao dịch trên chuỗi mỗi ngày (quy đổi cùng đơn vị). Đường trung bình động 90 ngày đóng vai trò bộ lọc thông thấp nhằm giảm tác động của các biến động khối lượng đột biến trong ngắn hạn. Theo tài liệu nội bộ, ngưỡng $NVT > 90$ phản ánh vốn hóa thị trường đang vượt xa hoạt động sử dụng mạng thực tế [CẦN NGUỒN].

Để ước tính vốn hóa hợp lý đưa vào phép tính gộp cùng hai mô hình so sánh ngành và chiết khấu dòng tiền, mã nguồn `app/valuation/engine.py` cài đặt công thức đảo của phương trình (x-1) với mốc chuẩn hóa cố định:

$$
V_{NVT} = \frac{V_{onchain} \times NVT_{bm}}{1000} \tag{x-3}
$$

Trong đó $V_{NVT}$ là vốn hóa ước tính theo mô hình NVT (tỷ USD), $V_{onchain}$ là giá trị giao dịch trên chuỗi mỗi ngày (triệu USD) với điều kiện $V_{onchain} > 0$, và $NVT_{bm} = 60$ là mốc chuẩn hóa được chọn làm đại diện cho dải tham chiếu 55–65 trong tài liệu nội bộ [CẦN NGUỒN]. Phép chia cho 1000 đổi đơn vị từ triệu USD sang tỷ USD. Bảng x.3 trình bày kết quả tính toán của mô hình NVT trên bộ dữ liệu minh họa của đề tài.

Bảng x.3 Kết quả ước tính vốn hóa theo mô hình NVT trên dữ liệu minh họa

| Ký hiệu | Lĩnh vực | Trọng số NVT | Giao dịch trên chuỗi/ngày (triệu USD) | Vốn hóa NVT (tỷ USD) | Trạng thái |
|---|---|---:|---:|---:|---|
| `UNI` | `DEX` | 25% | 157 | 9,42 | Đủ dữ liệu |
| `AAVE` | `Lending` | 20% | 65 | 3,90 | Đủ dữ liệu |
| `ETH` | `Layer 1` | 60% | 6.700 | 402,00 | Đủ dữ liệu |
| `LINK` | `Oracle / Infra` | 40% | Thiếu dữ liệu | `null` | Chặn gộp giá hợp lý |

Kết quả trong Bảng x.3 cho thấy mô hình NVT có ảnh hưởng lớn nhất tới nhóm `Layer 1` (`ETH`, trọng số 60%) vì giá trị của mạng lưới nền tảng gắn trực tiếp với lưu lượng thanh toán trên chuỗi. Với `ETH`, khối lượng 6.700 triệu USD mỗi ngày tạo ra vốn hóa ước tính 402,00 tỷ USD. Kết quả này phụ thuộc trực tiếp vào khối lượng giả định nên chưa dùng để đánh giá độ sát thực tế của mô hình.

### Xử lý thiếu dữ liệu và giới hạn của mô hình NVT

Khi khối lượng giao dịch trên chuỗi bị thiếu (`None`) hoặc không dương (`<= 0`), hàm `evaluate` trong `app/valuation/engine.py` trả về `None` cho `NVT` thay vì tính ra 0. Cách xử lý này chặn phép gộp vốn hóa theo trọng số ở bước tiếp theo, giúp hệ thống không tạo ra mức giá hợp lý sai lệch hoặc tự ý phân bổ lại trọng số khi thiếu bằng chứng về lưu lượng mạng. Trường hợp `LINK` minh họa trực tiếp cơ chế này: hai mô hình so sánh ngành và chiết khấu dòng tiền vẫn hiển thị để tham khảo, trong khi giá hợp lý gộp và `Spread` được giữ trống kèm thông báo nguyên nhân rõ ràng.

Bên cạnh ưu điểm gọn nhẹ và minh bạch, cách triển khai hiện tại của mô hình NVT vẫn có ba giới hạn cần ghi nhận. Thứ nhất, mã nguồn mới áp dụng khối lượng giao dịch ngày gần nhất theo công thức (x-3) và chưa cài đặt đường trung bình động 90 ngày (`MA90`) theo công thức (x-2), nên đầu ra có thể nhạy với các ngày biến động khối lượng bất thường. Thứ hai, đề tài chưa có nguồn miễn phí cho khối lượng giao dịch trên chuỗi, nên `volume` của UNI, AAVE và ETH là giá trị giả định, còn LINK để trống. Thứ ba, hệ số mốc $NVT_{bm} = 60$ đang áp dụng đồng nhất cho tất cả lĩnh vực thay vì hiệu chỉnh riêng theo đặc thù từng nhóm giao thức và chu kỳ thị trường. Việc kết nối thêm nguồn dữ liệu chuỗi khối chuyên sâu và bổ sung bộ lọc `MA90` là hướng mở rộng có thể triển khai ở giai đoạn tiếp theo.
