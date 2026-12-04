CƠ SỞ LÝ THUYẾT VỀ BLOCKCHAIN, TOKEN VÀ CÁC MÔ HÌNH ĐỊNH GIÁ ĐỊNH LƯỢNG 

**1.1. Sổ Cái Phân Tán (Distributed Ledger Technology \- DLT)** 

Hệ thống cơ sở dữ liệu truyền thống (Centralized Database) lưu trữ tập trung tại một máy chủ dưới quyền quản trị của một bên trung gian. Mô hình này đối mặt với rủi ro lỗi đơn lẻ (Single Point of Failure) và nguy cơ dữ liệu bị chỉnh sửa nội bộ. 

**Blockchain** là một dạng chuyên biệt của Sổ cái Phân tán (DLT), vận hành trên mạng lưới ngang hàng P2P (Peer-to-Peer). Toàn bộ các nút mạng (Nodes) cùng lưu trữ, cập nhật và đồng bộ một bản sao lịch sử giao dịch. Các đặc tính cốt lõi bao gồm: *Tính phi tập trung (Decentralization)*, *Tính minh bạch (Transparency)* và *Tính bất biến (Immutability)*. 

**1.2. Cấu Trúc Khối (Block) và Liên Kết Chuỗi (Cryptographic Chaining)** 

**Cấu trúc Khối (Block):** Khối dữ liệu bao gồm hai phần: 

1\. *Block Header:* Chứa siêu dữ liệu gồm Version, Timestamp, Difficulty Target, Nonce, Merkle Root và Previous Hash (mã băm của khối tiền nhiệm). 

2\. *Block Body:* Danh sách các giao dịch đã được kiểm thực trong chu kỳ khối. 

**Hàm Băm Mật Mã Học (Cryptographic Hash Function \- SHA-256):** Hàm toán học một chiều chuyển đổi chuỗi dữ liệu đầu vào bất kỳ thành giá trị nhị phân/hex cố định 256-bit. Sở hữu tính *kháng tiền ảnh (Pre-image Resistance)* và *hiệu ứng tuyết lở (Avalanche Effect)*: biến đổi 1 bit đầu vào sẽ làm thay đổi ngẫu nhiên toàn bộ giá trị băm đầu ra. 

**Liên kết Chuỗi:** Mỗi khối mới ghi nhận giá trị Previous Hash vào Header của mình. Nếu dữ liệu của một khối trong quá khứ bị chỉnh sửa, mã băm của khối đó thay đổi, lập tức làm mất tính hợp lệ của toàn bộ các khối liên tiếp phía sau. 

**1.3. Cơ Chế Đồng Thuận (Consensus Mechanism)** 

Cơ chế đồng thuận là giao thức thuật toán cho phép các nút độc lập thống nhất về tính hợp lệ của sổ cái mà không cần bên thứ ba kiểm soát: 

**Proof of Work (PoW \- Bằng chứng Công việc):** Các nút mạng (Miners) cạnh tranh giải thuật toán toán học đòi hỏi tài nguyên tính toán lớn (Hashrate). Nút tìm ra nghiệm đầu tiên được quyền xác nhận khối và nhận phần thưởng phát hành (áp dụng trong Bitcoin). **Proof of Stake (PoS \- Bằng chứng Cổ phần):** Quyền xác thực khối được trao cho các nút ký quỹ tài sản số (Staking). Cơ chế phạt tịch thu tài sản (Slashing) được áp dụng nếu nút xác thực có hành vi gian lận (áp dụng trong Ethereum, Solana). 

**1.4. Mật Mã Khóa Bất Đối Xứng & Chữ Ký Số** 

Hệ thống định danh và kiểm soát tài sản sử dụng hệ mật mã đường cong elip (ECDSA/secp256k1): 

**Private Key (Khóa bí mật):** Giá trị số ngẫu nhiên 256-bit được chủ tài khoản bảo mật tuyệt đối, dùng để ký số (Digital Signature) xác thực chuyển giao tài sản. 

**Public Key & Địa chỉ ví (Address):** Giá trị suy biến toán học một chiều từ Private Key, dùng làm định danh công khai nhận giao dịch. 

**1.5. Hợp Đồng Thông Minh (Smart Contract) & Phí Gas** 

**Hợp đồng thông minh:** Là chương trình máy tính lưu trữ và thực thi tất định trên Máy ảo phân tán (như EVM \- Ethereum Virtual Machine). Smart contract tự động thực hiện các chỉ lệnh logic nghiệp vụ đã lập trình khi thỏa mãn các điều kiện đầu vào mà không chịu sự can thiệp của con người. 

**Phí Gas (Gas Fee):** Đơn vị đo lường khối lượng tài nguyên tính toán (CPU, bộ nhớ, băng thông) cần thiết để thực thi các chỉ lệnh trên EVM. Người dùng phải trả phí này cho người xác thực mạng bằng đồng tiền gốc của chuỗi khối. 

PHẦN 2: BẢN CHẤT TOKEN VÀ CÁC KHÁI NIỆM XOAY QUANH TOKEN 

**2.1. Bản Chất Kỹ Thuật: Token Là Gì?** 

**Token (Cryptographic Token)** là đơn vị tài sản số được phát hành và quản lý bằng mã nguồn Smart Contract triển khai trên một mạng Blockchain nền tảng hiện có. 

Về cấu trúc lập trình, một Token (điển hình theo chuẩn ERC-20) bản chất là một cấu trúc bảng ánh xạ số dư tài khoản nằm trong trạng thái lưu trữ của Smart Contract: 

**mapping(address \=\> uint256) public balanceOf;** 

Khi giao dịch chuyển giao X token từ địa chỉ A sang B diễn ra, Smart Contract cập nhật trạng thái: balanceOf\[A\] \= balanceOf\[A\] \- X và balanceOf\[B\] \= balanceOf\[B\] \+ X . Sự thay đổi trạng thái này được các nút mạng xác thực và lưu trữ vĩnh viễn trên sổ cái. 

**2.2. Phân Định Ranh Giới: Native Coin vs Smart Contract Token** 

| Tiêu chí  | Native Coin (Đồng tiền Gốc)  | Smart Contract Token (Tài sản Ứng dụng) |
| :---- | :---- | :---- |
| **Tầng kiến trúc**  | Tầng giao thức cơ sở (Layer 1 Blockchain Protocol).  | Tầng ứng dụng (Application Layer / DApp). |
| **Cơ chế khởi tạo**  | Định nghĩa tại mã nguồn giao thức chuỗi khối; sinh ra qua phần thưởng khối. | Định nghĩa bởi Smart Contract (chuẩn ERC-20, BEP-20, SPL) triển khai trên Layer 1\. |
| **Thanh toán phí Gas**  | Dùng trực tiếp làm nhiên liệu thanh toán chi phí giao dịch toàn mạng. | Không thể tự trả gas; mọi giao dịch phải dùng coin của Layer 1 nền tảng (chuyển UNI tốn ETH). |
| **Ví dụ tiêu biểu**  | Bitcoin (BTC), Ethereum (ETH), Solana (SOL).  | Uniswap (UNI), Aave (AAVE), Chainlink (LINK), Tether (USDT). |

┌────────────────────────────────────────────────────────────────────────┐  
│ TẦNG 4: TẦNG GIAO DIỆN & TƯƠNG TÁC (PRESENTATION / INTERFACE LAYER)      
│ \- Ứng dụng Web / Mobile (Streamlit, React, Vue)                                                                                                          │  
│ \- Ví người dùng (MetaMask, Phantom), Web3 Libraries (Web3.py, Ethers)    
└───────────────────────────────────▲────────────────────────────────────┘  
                                                                                             │  
┌──────────────────────────────────       ───────────────────────────────────┐  
│ TẦNG 3: TẦNG ỨNG DỤNG & HỢP ĐỒNG THÔNG MINH (APPLICATION LAYER)          
│ \- Các Smart Contract (Solidity, Rust) chạy trên máy ảo phân tán          
│ \- Nơi sinh ra và quản lý các SMART CONTRACT TOKEN (UNI, AAVE, LINK)                                                             │  
│ \- Các phân mảng: DEX (Uniswap), Lending (Aave), Oracle (Chainlink)       
└───────────────────────────────────▲────────────────────────────────────┘  
                                  			        │  
┌──────────────────────────────────       ────────────────────────────────────┐  
│ TẦNG 2: TẦNG MỞ RỘNG QUY MÔ (LAYER 2 \- EXECUTION & SCALING LAYER)        
│ \- Xử lý tính toán khối lượng lớn ngoài chuỗi chính (Off-chain)            
│ \- Công nghệ Rollups: Optimistic Rollups (Arbitrum, OP), ZK-Rollups       
│ \- Định kỳ gửi bằng chứng xác thực và trạng thái gộp về Layer 1           
└───────────────────────────────────▲────────────────────────────────────┘  
                                                                                             │  
┌───────────────────────────────────     ───────────────────────────────────┐  
│ TẦNG 1: TẦNG GIAO THỨC CƠ SỞ (LAYER 1 \- BASE / SETTLEMENT LAYER)         
│ \- Mạng ngang hàng P2P, Thuật toán đồng thuận (PoW, PoS)                  
│ \- Cấu trúc sổ cái, Cây Merkle, Máy ảo thực thi cốt lõi (EVM)             
│ \- Nơi phát hành và vận hành NATIVE COIN (BTC, ETH, SOL)                  
│ \- Đảm bảo tính bảo mật tối thượng và xác thực trạng thái cuối cùng       
└──────────────────────────────────────────────────────────────**────────**

**2.3. Phân Loại Token Theo Chức Năng Kinh Tế (Token Taxonomy)** 

**Governance Token (Token Quản trị):** Đại diện cho quyền biểu quyết trong Tổ chức tự trị phi tập trung (DAO). Người sở hữu tham gia thông qua các đề xuất nâng cấp tham số giao thức hoặc sử dụng quỹ kho bạc (Treasury). *Ví dụ: UNI, AAVE, COMP.* **Utility Token (Token Tiện ích):** Phương tiện thanh toán bắt buộc để tiếp cận dịch vụ hạ tầng mạng phi tập trung. *Ví dụ: LINK (trả phí dịch vụ mạng lưới Oracle Chainlink), FIL (trả phí lưu trữ Filecoin).* 

**Revenue-Sharing Token (Token Tích lũy Dòng tiền):** Mô hình phân bổ một phần phí dịch vụ thu được từ người dùng cho người tham gia khóa token (Staking) hoặc kích hoạt cơ chế Mua lại và Hủy (Buyback & Burn). *Ví dụ: MKR, GMX, SNX.* **Stablecoin (Token Neo giá):** Token duy trì tỷ giá cố định \$1.00 USD qua cơ chế bảo chứng bằng tài sản pháp định (USDT, USDC) hoặc cơ chế ký quỹ thế chấp vượt mức (DAI). 

**2.4. Hệ Thống Chỉ Số Kinh Tế Học Token (Tokenomics Metrics)** 

| Chỉ số  | Định nghĩa và Ý nghĩa Định lượng |
| :---- | :---- |
| **Circulating Supply**  | Khối lượng token hiện đang tự do luân chuyển trên thị trường thứ cấp. |
| **Total Supply**  | Tổng số lượng token đã được phát hành trừ đi lượng token đã bị hủy bỏ vĩnh viễn (Burned). |
| **Max Supply**  | Giới hạn phát hành tối đa theo quy tắc thuật toán (BTC là 21,000,000; nhiều token không có Max Supply). |
| **Market Cap**  | Vốn hóa thị trường: Market Cap \= Current Price × Circulating Supply . |
| **FDV (Fully Diluted)**  | Định giá pha loãng toàn phần: FDV \= Current Price × Max Supply . |
| **Tỷ số FDV / Market Cap**  | Thước đo rủi ro pha loãng nguồn cung: Tỷ số càng lớn (\> 1.5x) phản ánh lượng lớn token chưa mở khóa (Vesting). |
| **TVL (Total Value Locked)**  | Tổng giá trị tài sản tính bằng USD được người dùng ký quỹ trong các hợp đồng thông minh của giao thức. |

**2.5. Cơ Sở Xác Lập Giá Trị Nội Tại của Token** 

Giá trị nội tại của một Token được xác lập dựa trên 5 nhân tố cơ bản: 

1\. **Quyền Biểu Quyết Ngân Quỹ DAO:** Giá trị quyền kiểm soát dòng tiền và tài sản dự trữ trong quỹ kho bạc (Treasury). 

2\. **Dòng Tiền Phí Giao Thức (Protocol Revenue):** Khả năng tạo ra dòng tiền thật từ phí sử dụng dịch vụ của người dùng (ví dụ: phí giao dịch trên DEX, chênh lệch lãi suất trên Lending). 

3\. **Định Luật Metcalfe (Hiệu ứng Mạng lưới):** Giá trị mạng lưới tỷ lệ thuận với bình phương quy mô người dùng (\$V \\propto n^2\$). Mức độ tích hợp của token vào hệ sinh thái DeFi càng lớn thì cầu nắm giữ càng cao. 

4\. **Quy Mô Tài Sản Ký Quỹ (TVL):** Phản ánh tính thanh khoản và mức độ tin cậy của người dùng đối với bảo mật của smart contract.

 5\. **Cơ Chế Cung Tiền Cố Định:** Tính khan hiếm được bảo đảm bằng thuật toán, loại bỏ rủi ro gia tăng nguồn cung tùy tiện. 

PHẦN 3: BÀI TOÁN CỦA ĐỀ TÀI R VÀ 4 MÔ HÌNH ĐỊNH GIÁ ĐỊNH LƯỢNG   
**Phần 1 và Phần 2** chỉ là phần lý thuyết, đến phần 3 sẽ là phần vận dụng   
Phần 3 sẽ áp dụng các mô hình tài chính định lượng để loại bỏ các yếu tố biến động rác

\-\> Có thể hiểu quy trình như sau 

* *Đầu vào (Inputs):* Dữ liệu thị trường thời gian thực (Giá, Khối lượng giao dịch, Cung tiền) và dữ liệu on-chain (TVL, Doanh thu phí giao thức).  
* *Hàm xử lý (Processing Function):* Áp dụng các mô hình tài chính định lượng để triệt tiêu yếu tố biến động cảm tính.  
* *Đầu ra (Outputs):* Giá trị hợp lý ước tính và Tỷ lệ độ lệch giá trị 


**3.1. Bài Toán Đặt Ra Trong Đề Tài R** 

Thị trường tài sản mã hóa thiếu vắng các chuẩn mực kiểm toán tài chính truyền thống, dẫn đến hiện tượng giá cả thị trường bị chi phối bởi yếu tố đầu cơ ngắn hạn. Mục tiêu của Đề tài R là thiết lập hệ thống định lượng thu thập dữ liệu on-chain và thị trường thời gian thực, áp dụng 4 mô hình toán học độc lập để xác định **Giá trị Hợp lý (Fair Price)** và phát hiện các trường hợp định giá sai lệch (Mispricing): 

**Spread (%) \= \[(Current\_Market\_Price \- Fair\_Price) / Fair\_Price\] × 100%** 

Spread \< \-20% : **STRONG BUY / UNDERVALUED** — Thị giá thấp hơn giá trị nội tại trên 20% (Biên an toàn cao). \-20% ≤ Spread ≤ \+20% : **FAIR VALUE / HOLD** — Thị giá phản ánh cân bằng giá trị nội tại. 

\+20% \< Spread ≤ \+50% : **OVERVALUED / CAUTION** — Thị giá vượt trên giá trị cơ bản (Dấu hiệu đầu cơ). 

Spread \> \+50% : **STRONG SELL / BUBBLE RISK** — Định giá bong bóng, cảnh báo rủi ro điều chỉnh giảm sâu. 

**3.2. Mô Hình 1: Network Value to Transactions (NVT Model):**

 Đo lường HIỆU QUẢ HOẠT ĐỘNG MẠNG LƯỚI THỰC TẾ   

**NVT \= Market\_Cap / Daily\_OnChain\_Volume** 

**NVT\_Signal \= Market\_Cap / MA90(Daily\_OnChain\_Volume)** 

**Fair\_Cap\_NVT \= Current\_Daily\_Volume × Benchmark\_NVT (Chuẩn hóa: 55 \- 65\)** 

**Cơ sở định lượng:** NVT đo lường tỷ số giữa vốn hóa thị trường và giá trị giao dịch thực tế trên mạng lưới chuỗi khối. Đường trung bình động 90 ngày (MA90) đóng vai trò bộ lọc thông thấp (Low-pass filter) nhằm khử nhiễu dao động ngắn hạn. Ngưỡng NVT \> 90 phản ánh giá trị vốn hóa tăng trưởng tách rời hoạt động sử dụng mạng thực tế. 

**3.3. Mô Hình 2: Bội Số Định Giá So Sánh (Relative Multiples Model)** 

So sánh HIỆU QUẢ SINH DOANH THU VỚI TOÀN NGÀNH   


**• Price-to-Sales (P/S) \= Market\_Cap / Annualized\_Protocol\_Revenue** 

**• Price-to-Fees (P/F) \= Market\_Cap / Annualized\_Total\_Fees** 

**• Price-to-TVL (P/TVL) \= Market\_Cap / Total\_Value\_Locked** 

**• Fair\_Cap\_Relative \= Annualized\_Protocol\_Revenue × Sector\_Median\_PS** 

**Cơ sở định lượng:** Doanh thu năm được ngoại suy từ dữ liệu 30 ngày gần nhất (\$ imes 12\$). Phương pháp so sánh bội số của tài sản với trung vị ngành (Sector Median) giúp xác định vị thế định giá tương đối trong nhóm tài sản cùng lĩnh vực. 

**3.4. Mô Hình 3: Chiết Khấu Dòng Tiền (Crypto DCF \- Gordon Growth Model)** 

Xác định GIÁ TRỊ NỘI TẠI TUYỆT ĐỐI TỪ DÒNG TIỀN 

**Fair\_Cap\_DCF \= \[CF₀ × (1 \+ g)\] / (WACC\_crypto \- g)** 

**• CF₀: Doanh thu giao thức tạo ra hàng năm (Annualized Protocol Revenue)** 

**• g: Tốc độ tăng trưởng dài hạn kỳ vọng (Chuẩn hóa g \= 3%)** 

**• WACC\_crypto: Tỷ suất chiết khấu phản ánh chi phí vốn rủi ro (Chuẩn hóa WACC \= 20%)** 

**Luận cứ chiết khấu WACC \= 20%:** Do tính biến động cao của thị trường và các rủi ro hệ thống đặc thù (rủi ro khai thác lỗ hổng Smart Contract, rủi ro pháp lý), tỷ suất chiết khấu trong Crypto được chuẩn hóa ở mức 20% (so với 8-12% của tài chính truyền thống). 

**3.5. Mô Hình 4: Kiểm Soát Rủi Ro Pha Loãng Cung Tiền (Dilution Penalty)** 

Kiểm soát RỦI RO LẠM PHÁT NGUỒN CUNG TƯƠNG LAI 

**Dilution\_Multiple \= FDV / Market\_Cap** 

**Penalty\_Factor \= min(0.40, max(0.0, (Dilution\_Multiple \- 1.5) / 5.0))** 

**Final\_Fair\_Cap \= Raw\_Composite\_Cap × (1.0 \- Penalty\_Factor)** 

**Luận cứ điều chỉnh:** Khi \$FDV / MCap \> 1.5\$, áp lực nguồn cung từ lịch mở khóa token (Vesting) tạo ra rủi ro pha loãng thị giá. Thuật toán tự động áp dụng hệ số phạt chiết khấu lên đến 40% giá trị hợp lý gộp. 

PHẦN 4: KIẾN TRÚC THƯ MỤC DỰ ÁN VÀ MA TRẬN TRỌNG SỐ SECTOR 

**4.1. Kiến Trúc Phân Tầng Decoupled** 

**LUỒNG XỬ LÝ DỮ LIỆU CỐT LÕI:** 

Data Layer (Linh) ➔ Model Layer (Ly) ➔ Valuation Engine Layer (Minh) ➔ UI Layer (Lương) 

**Data Layer:** Thu thập dữ liệu từ CoinGecko API v3 và DeFiLlama API; vận hành bộ đệm Local File Cache (TTL 1800s) triệt tiêu lỗi HTTP 429 Rate Limit. 

**Model Layer:** Cài đặt độc lập 4 thuật toán định lượng (NVT, Relative Multiples, DCF, Dilution Factor). 

**Valuation Engine:** Phân loại nhóm ngành (Sector), áp dụng ma trận trọng số, tính toán Fair Value và phân tích tín hiệu Spread.

 **UI Layer:** Hiển thị Dashboard Streamlit, biểu đồ cột so sánh và Biểu đồ Radar 5 trục bằng Plotly. 

**4.2. Ma Trận Trọng Số Hợp Nhất Theo Lĩnh Vực (Sector Weighting Matrix)** 

Phần 3 đưa ra 4 mô hình hoạt động độc lập, thì "Ma trận trọng số hợp nhất theo lĩnh vực" ở mục 4.2 sẽ quyết định cách **nhào nặn và kết hợp 4 kết quả** từ các mô hình của phần 3 lại với nhau (ví dụ: nhóm DEX ưu tiên DCF, nhóm Layer 1 ưu tiên NVT) để tạo ra một điểm số đánh giá duy nhất. 

**1\. Ma Trận Trọng Số Hợp Nhất Theo Lĩnh Vực (Sector Weighting Matrix) là gì?**

Về bản chất, đây là một bảng quy định tỷ lệ phần trăm (trọng số) mà mỗi mô hình toán học sẽ đóng góp vào kết quả định giá cuối cùng của một đồng token. Nó quyết định xem công thức định giá sẽ "nghiêng" về chỉ số nào (như Dòng tiền \- DCF, Hoạt động mạng lưới \- NVT, hay Bội số so sánh ngành \- Relative Multiples) khi tính toán giá trị hợp lý.

**2\. Tại sao lại cần ma trận này?**

Thị trường tiền mã hóa có nhiều loại token phục vụ các mục đích kinh doanh hoàn toàn khác nhau, do đó không thể áp dụng một công thức cào bằng cho tất cả. Ma trận này giúp điều chỉnh "thước đo" sao cho phù hợp với đặc thù kinh tế của từng lĩnh vực để đưa ra kết quả định giá chính xác nhất:

* Nhóm Sàn giao dịch (DEX) và Cho vay (Lending): Các dự án như Uniswap hay Aave có dòng tiền từ phí giao dịch trực tiếp rất minh bạch, lãi vay ổn định và lượng tài sản ký quỹ (TVL) thế chấp cao. Vì độ tin cậy khi dự phóng dòng tiền vượt trội, mô hình Chiết khấu dòng tiền (DCF) được đặt làm trọng tâm với tỷ trọng cao nhất là 40% \- 45%.


* Nhóm Nền tảng cơ sở (Layer 1 / Layer 2): Giá trị mạng lưới của nhóm này phụ thuộc chủ yếu vào lưu lượng các giao dịch thanh toán diễn ra trực tiếp trên chuỗi (on-chain). Do đó, mô hình đánh giá mạng lưới (NVT) được ưu tiên tuyệt đối với trọng số lên tới 60%.


* Nhóm Hạ tầng và Dữ liệu (Oracle / Infra): Việc định giá nhóm này phản ánh nhu cầu truy vấn dữ liệu từ các ứng dụng được tích hợp trong hệ sinh thái. Vì thế, trọng số được chia đều 40% cho mô hình định giá so sánh (w\_rel) và 40% cho hiệu quả mạng lưới (w\_nvt).

| Lĩnh vực (Sector) | w\_rel (P/S,  P/TVL) | w\_nvt (Mạng  lưới) | w\_dcf (Dòng tiền)  | Luận chứng Phân bổ Trọng số |
| :---- | :---- | :---- | ----- | :---- |
| DEX (Uniswap, Curve)  | 35%  | 25%  | 40%  | DEX có dòng tiền phí giao dịch trực tiếp minh bạch; DCF là mô hình trọng tâm. |
| Lending (Aave, Maker)  | 35%  | 20%  | 45%  | Lãi vay ổn định và TVL thế chấp cao; độ tin cậy dự phóng dòng tiền vượt trội. |
| Layer 1 / Layer 2  | 20%  | 60%  | 20%  | Giá trị mạng lưới phụ thuộc chủ yếu vào lưu lượng giao dịch thanh toán on-chain (NVT). |
| Oracle / Infra  | 40%  | 40%  | 20%  | Định giá phản ánh nhu cầu truy vấn dữ liệu từ các ứng dụng tích hợp trong hệ sinh thái. |

**4.3. Phân Công Nhiệm Vụ Kỹ Thuật 4 Thành Viên** 

Tài liệu kỹ thuật nội bộ • Đề tài R (CSE465) Trang 6 