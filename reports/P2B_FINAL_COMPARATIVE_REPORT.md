# P2-B V2: Báo cáo tổng hợp cuối cùng: Độ nhạy theo benchmark (VNINDEX so với B1-LOO)

- **Ngày thực hiện:** 29/11/2026.
- **Phạm vi:** `resid_bear_2022` và `resid_normal_2024`, theo `reports/P2B_MINIMAL_IMPLEMENTATION_SPEC_V2.md` (V2) và `reports/P2_RESEARCH_AND_IMPLEMENTATION_PLAN.md` §7.2.1, §14.1.
- **Nguồn số liệu:** mọi con số được đọc lại trực tiếp từ output của hai run (mục 10) khi viết báo cáo này. Báo cáo không chạy thêm phép tính nghiên cứu nào.
- **Ký hiệu:**
  - **[O]** đọc trực tiếp từ output;
  - **[R]** được xác nhận trong một lần review (ghi rõ review nào);
  - **[D]** nhận định của người viết.

---

## 1. Executive Summary

**Mục tiêu.** P2-B kiểm tra xem cấu trúc phần dư, đặc biệt là nhóm 12 ngân hàng lõi, có **thay đổi khi đổi biến thị trường** trong mô hình phần dư hay không. Hai benchmark được so sánh:
- **B0:** VNINDEX, giống P1 và P2-A;
- **B1-LOO:** trung bình đều lợi suất log của các mã **khác** mã đang xét.

P2-B không lặp lại phân tích độ ổn định Bootstrap của P2-A, mà kiểm tra một giả định khác: lựa chọn benchmark.

**Hai cửa sổ:** Bear 2022 (214 phiên) và Normal 2024 (250 phiên), cùng một tập 300 cổ phiếu.

**Kết quả chính ở K = 8 [O]:**

| | Bear 2022 | Normal 2024 |
|---|---|---|
| Δ₁ (trung vị ρ̄ của 12 mã lõi) | +0,013977 → `not_sensitive` | +0,051466 → `not_sensitive` |
| Δ₂ (trung vị chênh lệch 66 cặp lõi) | +0,144574 → `sensitive` (**sát ngưỡng**) | +0,177508 → `sensitive` |
| J₃ (cụm chứa lõi B0 so với B1) | 14/59 = 0,237288 → `sensitive` | 15/60 = 1/4 = 0,25 → `sensitive` |
| **Nhãn tổng hợp** | **`sensitive`** | **`sensitive`** |

**Kết luận [D]:**
- Ở cả hai cửa sổ, cấu trúc phân cụm của phần dư quanh nhóm ngân hàng **nhạy** với lựa chọn benchmark.
- 12 mã lõi vẫn nằm chung một cụm dưới cả hai benchmark. Tuy vậy, cụm chứa chúng mở rộng từ 14–15 mã lên 59–60 mã, và phần lớn phân hoạch K = 8 thay đổi (ARI ≈ 0,03).
- Theo V2, nhãn "nhạy" có nghĩa là **giả thuyết hiệu ứng cơ học do VNINDEX gia quyền vốn hóa không bị loại trừ**.

**Giới hạn diễn giải:**
- δ = 1/√n_min là ngưỡng thực dụng về độ lớn, **không** phải kiểm định thống kê.
- Kết quả không chứng minh quan hệ nhân quả, ý nghĩa thống kê hay ý nghĩa kinh tế.
- Chỉ có hai cửa sổ và một benchmark thay thế.
- P2-B **không** thay đổi phân loại của P2-A.

---

## 2. Research Background and Objectives

### 2.1 Vì sao cần P2-B sau P2-A
- P2-A đo **độ ổn định Bootstrap**: phân hoạch có lặp lại khi lấy mẫu lại các khối ngày hay không, với VNINDEX luôn là biến thị trường.
- Ở nhánh resid, P2-A cho thấy nhóm 12 ngân hàng lõi đạt `pattern` và cụm P1 chứa lõi chỉ đạt `weak` ở K = 8 (Bear J̄ = 0,561739; Normal J̄ = 0,596128). Nguồn: `reports/P2A_FINAL_FOUR_CASE_COMPARATIVE_REPORT.md` §6.4, §9.
- Báo cáo P2-A (§9.5) và các báo cáo P1 resid để ngỏ một **giả thuyết thay thế**: VNINDEX là chỉ số gia quyền vốn hóa, các ngân hàng lớn chiếm tỷ trọng cao trong đó. Khi trừ VNINDEX, phần dư của chính các mã này có thể bị đẩy về cùng một phía, và chúng bị ghép cụm một phần vì cách xây dựng phần dư chứ không hoàn toàn vì quan hệ kinh tế.
- Ổn định Bootstrap không trả lời được giả thuyết này, vì một cụm có thể lặp lại qua mọi lần lấy mẫu mà vẫn là sản phẩm của benchmark.

### 2.2 Benchmark ảnh hưởng phần dư như thế nào
Phần dư của mã i là phần lợi suất không được benchmark giải thích. Khi đổi benchmark, ba thứ cùng thay đổi:
- (a) hệ số β_i;
- (b) phần dư ε_i và do đó tương quan phần dư ρ_ij;
- (c) khoảng cách d_ij = √(2(1−ρ_ij)), và từ đó toàn bộ cây phân cụm.

Nếu benchmark chứa nhiều mã cùng ngành với tỷ trọng lớn, phần biến động chung của ngành đó bị trừ đi nhiều hơn. Ngược lại, nếu benchmark chia đều trọng số, phần biến động chung còn lại trong phần dư sẽ khác.

### 2.3 Câu hỏi nghiên cứu
**RQ-P2B:** khi thay VNINDEX (B0) bằng benchmark trọng số bằng nhau loại chính mã (B1-LOO), cấu trúc phần dư quanh 12 ngân hàng lõi ở K = 8 **nhạy hay không nhạy**, theo các tiêu chí đã chốt trước trong V2?

### 2.4 Phạm vi
Phạm vi chỉ gồm `resid_bear_2022` và `resid_normal_2024`, vì nhánh raw không dùng benchmark. Không có B1-incl, B2, B3, B4, Bootstrap dưới benchmark mới, phân tích nhân quả hay dự báo (V2 §1).

---

## 3. Data and Input Provenance

| [O] | Bear 2022 | Normal 2024 |
|---|---|---|
| Cửa sổ (lịch VNINDEX chuẩn) | 2022-01-06 → 2022-11-15, **214 phiên** | 2024-01-02 → 2024-12-31, **250 phiên** |
| Số cổ phiếu | 300 | 300 |
| Ngưỡng độ phủ: n_t ≥ ⌈0,9 · 300⌉ | 270 | 270 |
| Số phiên bị loại theo độ phủ | 0 (n_t thấp nhất 296) | 0 (n_t thấp nhất 296) |
| n_min (số phiên chung ít nhất của một cặp) | **195** | **231** |
| δ = 1/√n_min | 0,0716115 | 0,0657952 |

**Input được ghim [O]** (`metadata/run_config.json`, `manifest.json`, `preregistration.json` của từng run). Mỗi case dùng đúng 7 input của P2-A:

| Vai trò | Bear 2022 | Normal 2024 |
|---|---|---|
| returns (`main_<kỳ>_log_return_wide.csv`) | `95216b80dd39…` | `3a96fe7c97a4…` |
| symbols (`main_symbols.csv`) | `b3b1a3034f8d…` | (chung) |
| index (VNINDEX, `index_calendar_ohlc.parquet`) | `6ea91806befc…` | (chung) |
| universe (ICB, snapshot 25/11/2026) | `60715c2b91ff…` | (chung) |
| p1_labels | `d5d417b8f360…` | `e06f5d3ddb69…` |
| p1_dist | `3b4c398cc021…` | `3bf6ba9a667f…` |
| p1_corr | `585184fa983c…` | `aee87572cbb3…` |

- **Kiểm tra trước khi chạy:** mỗi input phải khớp SHA ghim và mọi nguồn đối chiếu (SHA256SUMS, manifest, run_config tiền phân cụm, JSON đi kèm). Nếu không, chương trình dừng trước khi đọc dữ liệu.
- **Nhãn Bootstrap P2-A** (`bootstrap/labels_k8.csv` của run P2-A cùng case) cũng được ghim SHA:
  - Bear: `stability_resid_bear_2022_B300_L6_20261128T121525_182047Z`, `87f0931cdab7…`;
  - Normal: `stability_resid_normal_2024_B300_L6_20261128T144251_926592Z`, `ac105ac2e953…`.
  - Nhãn này **chỉ** dùng cho phép đối chiếu mô tả ở mục 5.6, không dùng để phân loại.
- Ngân hàng được xác định theo mã ngành ICB 8355 trong snapshot universe: 24 mã, cả 12 mã lõi đều thuộc nhóm này.

---

## 4. Methodology

### 4.1 B0: VNINDEX
Với mỗi mã i và phiên t ∈ O_i (các phiên mã i có lợi suất):

$$r_{t,i} = \alpha_i^{(0)} + \beta_i^{(0)}\, m_t + \varepsilon_{t,i}^{(0)}, \qquad m_t = \text{lợi suất log của VNINDEX}.$$

- B0 được **ước lượng lại** bằng đúng đường code của P2-A (`stability.reference_check`, `stability.replicate_once`), trên đúng tập phiên của P1.
- **Cổng tham chiếu:** ρ, D và nhãn K = 2…10 của B0 phải trùng **tuyệt đối** với P1 đã ghim; sai thì dừng, không chạy B1.

### 4.2 B1-LOO: benchmark trọng số bằng nhau, loại chính mã
Gọi A_t là tập mã có lợi suất ở phiên t, n_t = |A_t| và S_t = Σ_{j∈A_t} r_{t,j}. Với t ∈ O_i:

$$m^{(1)}_{t,i} = \frac{S_t - r_{t,i}}{n_t - 1} = \frac{1}{n_t-1}\sum_{j \in A_t,\ j\neq i} r_{t,j}.$$

- Mỗi mã có **benchmark riêng**, không chứa chính mã đó.
- Ô thiếu (NaN) bị **loại** khỏi tổng và khỏi n_t, không bị thay bằng 0, không được điền hay nội suy.
- Dùng **cùng lịch chuẩn và cùng tập phiên O_i** như B0. Lịch chuẩn là lịch VNINDEX gốc; ma trận lợi suất được reindex theo lịch này trước khi tính độ phủ.
- **Hai kiểm tra B1-LOO:**
  - lúc chạy, bản vector hóa được so với một vòng lặp tham chiếu trực tiếp, với dung sai 1e−12;
  - **bất biến +10**: cộng 10 vào r_{t,i} thì m^{(1)}_{t,i} không đổi, còn benchmark của mọi mã j ≠ i ở phiên t tăng đúng 10/(n_t − 1).

### 4.3 Ước lượng OLS và phần dư
Với mỗi benchmark b ∈ {0, 1}: ε^{(b)}_{t,i} = r_{t,i} − α̂_i^{(b)} − β̂_i^{(b)} m^{(b)}_{t,i}, ước lượng bằng OLS trên O_i.
- Hàm OLS của B1 dùng cùng bộ ước lượng với `pre_clustering.market_model`. Một test xác nhận hai hàm cho kết quả trùng từng bit khi mọi cột benchmark đều là VNINDEX.
- Trước khi ước lượng có các kiểm tra: |O_i| ≥ 60, phương sai benchmark > 0, hạng ma trận thiết kế bằng 2, giá trị hữu hạn.

### 4.4 Phân cụm
- Pearson pairwise-complete (tối thiểu 60 phiên chung).
- Khoảng cách d = √(2(1−ρ)).
- `squareform(checks=True)`, **average linkage**, `cut_tree`, nhãn chuẩn hóa. Đây là đúng quy trình P1; không dùng Ward hay K-means.
- **K = 8 là phân tích chính**; K = 2 và K = 10 chỉ để mô tả.

### 4.5 Chỉ số độ nhạy và quy tắc phân loại (V2 §5–6)
Gọi G là 12 mã lõi {ACB, BID, CTG, MBB, MSB, OCB, SHB, STB, TCB, TPB, VIB, VPB} và ρ̄^{(b)}_i = (1/299) Σ_{j≠i} ρ^{(b)}_{ij}.

- **Δ₁** = median_{i∈G} ρ̄^{(1)}_i − median_{i∈G} ρ̄^{(0)}_i.
- **Δ₂** = median_{(a,b) ∈ G, a<b} (ρ^{(1)}_{ab} − ρ^{(0)}_{ab}), tức trung vị của **66 chênh lệch theo cặp**.
- **J₃** = |C⁽⁰⁾ ∩ C⁽¹⁾| / |C⁽⁰⁾ ∪ C⁽¹⁾|, tính bằng phân số chính xác. C^{(b)} là "cụm chứa lõi" ở K = 8: cụm có nhiều mã lõi nhất, hòa thì chọn cụm có mã nhỏ nhất theo chữ cái (quy tắc của P2-A).
- **Ngưỡng thực dụng:** δ = 1/√n_min. Với n quan sát độc lập, 1/√n xấp xỉ độ lệch chuẩn của một hệ số tương quan quanh 0. Ở đây δ **chỉ** dùng làm thang đo độ lớn: **không** phải kiểm định, không có p-value, và không được diễn giải thành ý nghĩa thống kê hay kinh tế.

| Chỉ số | `not_sensitive` | `partially_sensitive` | `sensitive` |
|---|---|---|---|
| Δ₁, Δ₂ | \|Δ\| < δ | δ ≤ \|Δ\| < 2δ | \|Δ\| ≥ 2δ |
| J₃ | J₃ ≥ 3/4 **và** C⁽¹⁾ chứa đủ **12/12** mã lõi | 1/2 < J₃ < 3/4, hoặc J₃ ≥ 3/4 nhưng < 12 mã lõi | J₃ ≤ 1/2 |
| **Tổng hợp** | cả ba so sánh `not_sensitive` | các trường hợp còn lại | so sánh J₃ `sensitive`, **hoặc** ≥ 2 so sánh `sensitive` |

- Các mốc 3/4 và 1/2 dùng lại đúng các điểm mút `stable` và `dissolved` của P2-A.
- Quy tắc diễn đạt (V2 §6.4): "nhạy" nghĩa là giả thuyết hiệu ứng cơ học **không bị loại trừ**; "không nhạy" nghĩa là giả thuyết đó **không được hỗ trợ** bởi phép so sánh này.
- n_min, δ, các ngưỡng và quy tắc được ghi vào `preregistration.json` **trước** khi tính B0 và B1.
- **ARI** (Adjusted Rand Index, độ tương đồng giữa hai phân hoạch sau khi hiệu chỉnh theo ngẫu nhiên) và **Silhouette** chỉ để mô tả.

---

## 5. Results

### 5.1 Độ phủ và kiểm tra đầu vào

| [O] | Bear 2022 | Normal 2024 |
|---|---|---|
| Số phiên / n_t thấp nhất | 214 / 296 | 250 / 296 |
| n_min / δ / 2δ | 195 / 0,0716115 / 0,1432230 | 231 / 0,0657952 / 0,1315903 |
| Phiên bị loại theo độ phủ | 0 | 0 |
| Cổng tham chiếu B0 (`reference/reference_check_b0.json`) | ρ, D trùng P1, sai lệch **0**; nhãn K = 2…10 và board trùng | ρ, D trùng P1, sai lệch **0**; nhãn K = 2…10 và board trùng |
| B1-LOO so với vòng lặp tham chiếu (`benchmark/b1_loo_check.json`) | sai lệch tối đa 6,2e−17 (< 1e−12); 64.092 ô xác định | sai lệch tối đa 5,6e−17 (< 1e−12); 74.907 ô xác định |
| Bất biến +10 [R] | Đạt (mục 6) | Đạt (mục 6) |

**Ý nghĩa [D]:**
- Cả hai cửa sổ đủ dữ liệu: không phiên nào bị loại, nên điều kiện dừng của V2 không bị kích hoạt.
- B0 trùng P1 tuyệt đối, nên mọi khác biệt giữa B0 và B1 dưới đây đều do đổi benchmark, không do khác dữ liệu hay khác quy trình.

### 5.2 Residual Bear 2022

| Chỉ số [O] | B0 (VNINDEX) | B1-LOO | Kết quả | Nhãn |
|---|---|---|---|---|
| Trung vị ρ̄ của 12 mã lõi | −0,004882 | +0,009095 | **Δ₁ = +0,013977** (= 0,195δ) | `not_sensitive` |
| ρ 66 cặp lõi: min / trung vị / max | 0,0576 / 0,2656 / 0,5231 | 0,1198 / 0,4015 / 0,6222 | **Δ₂ = +0,144574** (= 2,019δ); 61/66 cặp có \|chênh lệch\| ≥ δ; 66/66 cặp dương ở cả hai | `sensitive` |
| Cụm chứa lõi ở K = 8 | 14 mã (12 lõi + HDB, LPB) | 59 mã (20 ngân hàng ICB + 39 mã phi ngân hàng) | **J₃ = 14/59 = 0,237288**; 12/12 mã lõi vẫn cùng cụm; 45 mã thêm vào, 0 mã rời đi | `sensitive` |
| **Tổng hợp** | | | | **`sensitive`** |

**Mô tả (K = 8) [O]:**

| | B0 | B1-LOO |
|---|---|---|
| Cỡ cụm | 251 / 14 / 10 / 7 / 7 / 5 / 4 / 2 | 67 / 65 / 59 / 58 / 21 / 13 / 11 / 6 |
| ARI giữa B0 và B1 | 0,029018 | |
| Silhouette | 0,038966 | 0,033125 |
| Vi phạm bất đẳng thức tam giác | 0 | 0 |
| Mã lõi trong nhóm 30 mã có ρ̄ thấp nhất | 8 | 0 |
| Ngân hàng ICB trong nhóm 30 mã có ρ̄ thấp nhất | 12 | 0 |

**Diễn giải [D]:**
- **Δ₂ nằm sát ngưỡng.** Δ₂ chỉ vượt 2δ = 0,1432230 khoảng **0,0013513**, tức khoảng 1% của 2δ. Nhãn `sensitive` của So sánh 2 vì vậy rất sát ranh giới với `partially_sensitive`, và **không** được dùng để tăng độ chắc chắn của kết luận.
- Nhãn tổng hợp không phụ thuộc vào điểm sát ngưỡng này: J₃ = 0,237 ≤ 1/2 tự nó đã đủ để cho `sensitive` theo quy tắc tổng hợp.
- **Cụm khác hẳn:** dưới B1 có thêm các mã như SSI, VND, HCM, VCI (chứng khoán, theo cách gọi trong báo cáo P1; chưa kiểm bằng ICB trong P2-B), VIC, VHM, VRE, MSN, VNM, SAB. Phân hoạch K = 8 gần như thay đổi hoàn toàn (ARI ≈ 0,03): khối 251 mã của B0 tách thành nhiều cụm cỡ trung bình.

### 5.3 Residual Normal 2024

| Chỉ số [O] | B0 (VNINDEX) | B1-LOO | Kết quả | Nhãn |
|---|---|---|---|---|
| Trung vị ρ̄ của 12 mã lõi | −0,039367 | +0,012098 | **Δ₁ = +0,051466** (= 0,782δ) | `not_sensitive` |
| ρ 66 cặp lõi: min / trung vị / max | −0,0305 / 0,1895 / 0,4675 | 0,2033 / 0,3675 / 0,6409 | **Δ₂ = +0,177508** (= 2,698δ); 66/66 cặp có \|chênh lệch\| ≥ δ; số cặp dương 64 → 66 | `sensitive` |
| Cụm chứa lõi ở K = 8 | 15 mã (12 lõi + VCB, D2D, VC3) | 60 mã (16 ngân hàng ICB + 44 mã phi ngân hàng) | **J₃ = 15/60 = 1/4 = 0,25**; 12/12 mã lõi vẫn cùng cụm; 45 mã thêm vào, 0 mã rời đi | `sensitive` |
| **Tổng hợp** | | | | **`sensitive`** |

**Mô tả (K = 8) [O]:**

| | B0 | B1-LOO |
|---|---|---|
| Cỡ cụm | 238 / 16 / 15 / 13 / 8 / 4 / 4 / 2 | 64 / 60 / 54 / 34 / 29 / 29 / 21 / 9 |
| ARI giữa B0 và B1 | 0,028177 | |
| Silhouette | 0,010290 | 0,018882 |
| Vi phạm tam giác | 0 | 0 |
| Mã lõi / ngân hàng ICB trong nhóm 30 mã có ρ̄ thấp nhất | 12 / 17 | 0 / 0 |

**Diễn giải [D]:**
- Cả Δ₂ (2,70δ) và J₃ (0,25) đều nằm cách xa ngưỡng.
- Dưới B0, cụm chứa lõi có hai mã phi ngân hàng là D2D và VC3. Dưới B1 cụm này vẫn giữ hai mã đó, nhận thêm HDB, LPB, EIB cùng 42 mã phi ngân hàng khác (ví dụ HPG, HSG, GAS, VNM, MSN, MWG, SSI, VND), và không mã nào rời đi.

### 5.4 So sánh hai case

| Chỉ số (K = 8) [O] | Bear 2022 | Normal 2024 |
|---|---|---|
| δ | 0,0716115 | 0,0657952 |
| Δ₁ / (Δ₁/δ) / nhãn | +0,013977 / 0,195 / `not_sensitive` | +0,051466 / 0,782 / `not_sensitive` |
| Δ₂ / (Δ₂/δ) / nhãn | +0,144574 / 2,019 / `sensitive` (sát ngưỡng) | +0,177508 / 2,698 / `sensitive` |
| J₃ (\|∩\|/\|∪\|) / nhãn | 14/59 = 0,237288 / `sensitive` | 15/60 = 1/4 = 0,25 / `sensitive` |
| 12/12 mã lõi cùng cụm dưới B1 | Có | Có |
| Cỡ cụm chứa lõi B0 → B1 | 14 → 59 | 15 → 60 |
| Số mã thêm vào / rời đi | 45 / 0 | 45 / 0 |
| ARI (B0 so với B1) | 0,029018 | 0,028177 |
| Silhouette B0 → B1 | 0,038966 → 0,033125 | 0,010290 → 0,018882 |
| Mã lõi trong nhóm 30 mã ρ̄ thấp nhất B0 → B1 | 8 → 0 | 12 → 0 |
| **Nhãn tổng hợp** | **`sensitive`** | **`sensitive`** |

**Điểm giống nhau [O → D]:**
- Hai cửa sổ cho cùng một mẫu hình: nhãn tổng hợp `sensitive`; Δ₁ dưới δ nhưng Δ₂ ≥ 2δ và J₃ ≤ 1/2.
- 12 mã lõi vẫn cùng một cụm, nhưng cụm đó nhận thêm đúng 45 mã ở cả hai năm.
- Phân hoạch K = 8 gần như thay đổi hoàn toàn (ARI ≈ 0,03).
- **Việc giữ nguyên 12 mã lõi không có nghĩa là cấu trúc cụm không đổi.** Ranh giới cụm và phần còn lại của phân hoạch phụ thuộc mạnh vào benchmark.

**Điểm khác nhau:**
- Ở Bear 2022, Δ₂ sát ngưỡng 2δ; ở Normal 2024 thì cách xa.
- Dưới B0, trung vị ρ̄ của lõi âm rõ hơn ở Normal 2024 (−0,039 so với −0,005), nên dịch chuyển Δ₁ lớn hơn. Tuy vậy cả hai vẫn dưới δ.
- Silhouette giảm nhẹ ở Bear nhưng tăng nhẹ ở Normal. Cả hai đều rất thấp (≤ 0,04) và chỉ mang tính mô tả.

Hai cửa sổ khác nhau ở nhiều mặt cùng lúc (T, lịch, mức tương quan chung), nên các khác biệt trên **không** được quy cho trạng thái thị trường.

### 5.5 K = 2 và K = 10 (chỉ mô tả)

J₃ được ghi dưới dạng |C⁽⁰⁾ ∩ C⁽¹⁾| / |C⁽⁰⁾ ∪ C⁽¹⁾|, kèm phân số rút gọn như trong output, với |∪| = |C⁽⁰⁾| + |C⁽¹⁾| − |∩|.

| [O] | Bear 2022 | Normal 2024 |
|---|---|---|
| K = 2: \|C⁽⁰⁾\| → \|C⁽¹⁾\| | 296 → 175 | 15 → 133 |
| K = 2: \|∩\| / \|∪\| (thêm vào / rời đi) | 171 / 300 (4 / 125) | 15 / 133 (118 / 0) |
| K = 2: J₃ / ARI | 171/300 = 57/100 = 0,57 / −0,0071 | 15/133 = 0,112782 / 0,0349 |
| K = 10: \|C⁽⁰⁾\| → \|C⁽¹⁾\|; \|∩\| / \|∪\| | 14 → 59; 14 / 59 | 15 → 60; 15 / 60 |
| K = 10: J₃ / ARI | 14/59 = 0,237288 / 0,0443 | 15/60 = 1/4 = 0,25 / 0,0514 |
| 12/12 mã lõi cùng cụm dưới B1 (K = 2, 10) | Có / Có | Có / Có |

- K = 10 cho cùng cụm chứa lõi như K = 8 ở cả hai case.
- K = 2 phản ánh phép tách đầu tiên của cây nên khác nhau giữa hai năm.
- Ở Bear dưới B0, lõi nằm trong khối 296 mã. Dưới B1, 125 mã rời khỏi cụm chứa lõi và 4 mã (BCM, VHM, VIC, VRE) gia nhập. Hợp của hai cụm phủ toàn bộ 300 mã, nên J₃ = 171/300.
- Các kết quả này **không** thay thế K = 8.

### 5.6 Đối chiếu với Bootstrap P2-A (chỉ mô tả)
Đối chiếu với nhãn Bootstrap đã ghim của P2-A (`compare/bootstrap_reference_k8.json`): với mỗi replicate, tính Jaccard giữa cụm P1 chứa lõi và cụm khớp nhất của replicate đó.

| [O] | Bear 2022 | Normal 2024 |
|---|---|---|
| Số replicate hợp lệ | 300 | 300 |
| Số replicate có Jaccard ≤ J₃ | **38/300** (12,7%) | **0/300** |
| Jaccard từng replicate: min / q25 / trung vị / q75 / max | 0,05 / 0,50 / 0,619 / 0,70 / 1,00 | 0,275 / 0,50 / 0,60 / 0,691 / 0,882 |

**Diễn giải [D]:**
- Ở Normal 2024, mức thay đổi của cụm chứa lõi khi đổi benchmark lớn hơn mọi dao động do lấy mẫu lại quan sát được ở P2-A.
- Ở Bear 2022, mức thay đổi này nằm trong phần đuôi dưới (12,7%) của các dao động do lấy mẫu lại.
- Đây **chỉ là đối chiếu mô tả**: không phải kiểm định mới, không tham gia phân loại, và **không thay đổi** phân loại P2-A (lõi `pattern`; cụm P1 chứa lõi `weak` ở K = 8).

---

## 6. Independent Verification and Output Integrity

| Hạng mục | Kết quả | Loại bằng chứng |
|---|---|---|
| Mỗi run có **23 file**, đúng danh sách bắt buộc; `manifest.json` có **21 mục**, `SHA256SUMS.txt` có **22 mục**, tất cả khớp hash | Đạt | [O], đếm lại khi viết báo cáo này; cổng `verify_output` trong pipeline |
| 7/7 input pin và pin nhãn P2-A khớp file hiện tại; SHA code trong run_config trùng code đã duyệt (`benchmark_sensitivity.py` `24f7f665…`) | Đạt | [O] và [R] |
| Cổng nội dung trước khi công bố đã chạy và đạt: so lại mọi file, chạy lại B0 và B1 | Đạt | Suy ra từ code và việc run đã được công bố; output không lưu log riêng của cổng |
| B0 trùng P1 (ρ, D, nhãn K = 2…10, board) | Đạt | [O] `reference_check_b0.json`; [R] tính lại bằng OLS phương trình chuẩn và `pandas.corr`, lệch ≤ 1,2e−15 |
| B1-LOO sai lệch < 1e−12; bất biến +10 | Đạt | [O] `b1_loo_check.json`; [R] tại 200 ô và tại 100 ô khác: chính mã ≤ 1,6e−17, mã khác ≤ 2,8e−17 |
| Δ₁, Δ₂, J₃, nhãn, ARI, Silhouette tính lại khớp output | Đạt | [R] |
| Vi phạm tam giác = 0 (cả B0 và B1, cả hai case) | Đạt | [O] `diagnostics.json`; [R] đếm lại |

**Hai lớp review đã thực hiện, và giới hạn của từng lớp:**
- **Review sau triển khai do Claude thực hiện.** Claude cũng là người viết code và chạy hai run, nên đây **không phải** review độc lập về con người. Review dùng một script viết mới, đối chiếu trực tiếp với output:
  - tự hash từng file;
  - tính lại B0 bằng OLS phương trình chuẩn và `pandas.corr`;
  - viết lại benchmark LOO;
  - chạy UPGMA (average linkage) tự viết từ **300 singleton** xuống K = 2, cho phân hoạch khớp file ở mọi K = 2…10;
  - tính lại Silhouette bằng sklearn và đếm vi phạm tam giác.

  Kết luận: PASS WITH CONDITIONS, với 3 điều kiện về diễn giải, đã thể hiện ở mục 5.2 và mục 7.
- **Review của Codex** (theo thông tin chủ dự án cung cấp; trong `reports/` không có file báo cáo review này):
  - average linkage được kiểm độc lập ở **32 bước gộp từ K = 10 xuống K = 2**;
  - **chưa tái tạo độc lập toàn bộ các bước từ 300 singleton xuống K = 10**.
- **Hệ quả:** chưa có review **độc lập về con người** nào tái tạo toàn bộ cây phân cụm. Báo cáo này **không** tuyên bố mọi thành phần đã được review độc lập tuyệt đối.
- **Chưa xác minh lại trong bước này:** bộ test (127 test P2-B và 555 test hồi quy) và 33 mutation. Các kết quả này chỉ có trong báo cáo triển khai trước đó; Codex chưa xác minh độc lập bộ mutation.

---

## 7. Discussion

1. **Kết quả phụ thuộc lựa chọn benchmark.**
   - Dưới cả hai cửa sổ, cùng dữ liệu và cùng quy trình phân cụm, chỉ cần đổi biến thị trường là phân hoạch K = 8 gần như thay đổi hoàn toàn (ARI ≈ 0,03).
   - Như vậy cấu trúc phân cụm phần dư của P1/P2-A là cấu trúc **có điều kiện theo VNINDEX**, không phải một tính chất độc lập với lựa chọn mô hình.
2. **Benchmark ảnh hưởng tương quan phần dư.**
   - Dưới B0, nhiều ngân hàng lõi có ρ̄ âm hoặc gần 0 và nằm trong nhóm 30 mã có ρ̄ thấp nhất. Dưới B1, không còn mã lõi hay ngân hàng nào ở nhóm này.
   - Đồng thời, tương quan giữa các cặp ngân hàng lõi tăng rõ: trung vị 0,27 → 0,40 ở Bear, 0,19 → 0,37 ở Normal.
   - Điều này phù hợp với mô tả rằng VNINDEX trừ đi một phần biến động chung của nhóm ngân hàng lớn, còn B1 (mỗi mã chỉ có trọng số khoảng 1/299) trừ đi ít hơn. Đây là **diễn giải phù hợp với số liệu**, không phải cơ chế đã được kiểm định.
3. **Δ₁ `not_sensitive` không có nghĩa nhóm ngân hàng không đổi.** Δ₁ chỉ đo dịch chuyển **trung vị** của ρ̄ của 12 mã lõi. Trung vị này dịch chuyển dưới δ, nhưng thứ hạng của các mã lõi trong phân bố ρ̄ của toàn bộ 300 mã thay đổi mạnh (mục 5.2, 5.3), và tương quan theo cặp thay đổi rõ (Δ₂).
4. **Cụm giữ 12 mã lõi nhưng J₃ thấp.** J₃ đo **toàn bộ tập thành viên**. Cụm nhận thêm 45 mã, gồm nhiều mã phi ngân hàng, nên J₃ ≈ 0,24–0,25 dù không mã lõi nào rời đi. Hai đặc điểm khác nhau đang được đo:
   - **mức gắn kết nội bộ của lõi:** cao, vẫn cùng cụm dưới cả hai benchmark;
   - **mức ổn định của ranh giới cụm:** thấp, ranh giới thay đổi mạnh theo benchmark.
5. **Liên hệ với P2-A.**
   - P2-A cho thấy dưới VNINDEX, lõi chỉ đạt `pattern` và ranh giới cụm chỉ `weak` khi lấy mẫu lại.
   - P2-B cho thấy ranh giới đó còn phụ thuộc vào benchmark.
   - Hai kết quả cùng hướng (lõi tương đối bền, ranh giới không bền), nhưng là hai câu hỏi khác nhau. P2-B không làm tăng hay giảm các phân loại của P2-A.

---

## 8. Limitations

1. **Chỉ hai cửa sổ thời gian** (Bear 2022, Normal 2024). Không khái quát được cho giai đoạn khác.
2. **Chỉ một benchmark thay thế (B1-LOO).** Chưa có benchmark gia quyền vốn hóa sạch (B4 bị loại vì dữ liệu số cổ phiếu chỉ có snapshot năm 2026), chưa có benchmark không chứa ngân hàng (B2), cũng chưa có B3.
3. **B1 không phải chỉ số thị trường độc lập.** B1 là trung bình đều tính từ chính 300 mã được chọn theo universe hiện tại.
4. **Mẫu 300 cổ phiếu có thiên lệch:** chọn theo proxy thanh khoản tới ngày 25/11/2026, nên có thiên lệch lựa chọn, sống sót và nhìn trước. Nhãn ICB là snapshot năm 2026.
5. **δ là ngưỡng thực dụng, không phải kiểm định thống kê.** Lợi suất phụ thuộc theo thời gian, có đuôi dày và tương quan chéo, nên δ có thể đánh giá thấp độ bất định thực.
6. **Chưa có độ bất định cho Δ₁ và Δ₂.** P2-B không chạy Bootstrap dưới benchmark mới. Nhãn của Δ₂ ở Bear nằm sát ngưỡng (2,019δ).
7. **Kết quả phụ thuộc đặc tả phương pháp:** mô hình một nhân tố hệ số tĩnh, Pearson pairwise-complete (ma trận không PSD), average linkage, K cố định, quy tắc chọn cụm chứa lõi.
8. **Không suy luận nhân quả hay khả năng dự báo.** Báo cáo không đưa ra khuyến nghị đầu tư.
9. **Giới hạn kiểm chứng:** xem mục 6, gồm phạm vi các lần review, việc chưa có review độc lập tái tạo toàn bộ cây phân cụm, và test cùng mutation không được chạy lại trong bước này.

---

## 9. Conclusion

- Theo quy tắc chốt trước của V2, ở K = 8 **cả hai case đều có nhãn tổng hợp `sensitive`**: Δ₁ `not_sensitive`, Δ₂ `sensitive` (Bear sát ngưỡng), J₃ `sensitive`.
- **Cấu trúc phân cụm phần dư nhạy với lựa chọn benchmark.** Lõi 12 ngân hàng vẫn ở cùng nhau, nhưng ranh giới cụm và phần lớn phân hoạch thay đổi.
- Theo V2 §6.4, **giả thuyết hiệu ứng cơ học do VNINDEX gia quyền vốn hóa không bị loại trừ** bởi phép so sánh này.
- Kết quả **không chứng minh** quan hệ nhân quả, ý nghĩa thống kê hay ý nghĩa kinh tế của nhóm ngân hàng.
- **Không thay đổi kết luận P2-A:** lõi 12 ngân hàng vẫn `pattern`; cụm P1 chứa lõi vẫn `weak` ở K = 8 (Bear 0,561739; Normal 0,596128).

---

## 10. Reproducibility and Artifact References

| Thành phần | Bear 2022 | Normal 2024 |
|---|---|---|
| Run folder | `data/processed/benchmark_sensitivity_resid_bear_2022_20261129T083404_548606Z/` | `data/processed/benchmark_sensitivity_resid_normal_2024_20261129T085145_672777Z/` |
| `manifest.json` (SHA-256) | `41fda58a3c34c7ac8aeef8df2e6de5c00eabb3d1b2a4638f849dd6bd0770ea2a` | `2dcbe947ee1380c4208e7cb3e6154346e733a033a19ee2e6ba9be515a002f4dd` |
| `SHA256SUMS.txt` | `75f8411748aac16c1c79e82cffb057c86ca255bfd78bfd0a3975a614c4bc34e8` | `c341d5316ed662f09766ff9d77fa3375f18b58761e8726f54e9e7529b86bac64` |
| `preregistration.json` | `2789ab1603dc453ac507e1d46095ee67d6b69a50bbd26ba9a276a92443c103ca` | `c65d5f8f3f590ff0366b4aae49221aaae8d3b4dbb29b96041cc35cd3478557cb` |
| `summary/sensitivity_summary.json` | `07ae144897d2ecfe06ddf3c2269ea9c680077b96cba6c0a9f26d5ee3fc0a4964` | `7f5a7b038238e6d500b863847f5e74eab4a6a14dd8c8dc31ea5c2e61b6985136` |
| Diagnostics | `clustering/diagnostics.json` | `clustering/diagnostics.json` |
| Thời điểm tạo (`created_utc`) | 2026-11-29T08:34:04+00:00 | 2026-11-29T08:51:45+00:00 |

- **Code:**
  - `src/analysis/benchmark_sensitivity.py`: `24f7f665b50bc50d882a02ee131a083ea02becf929306fdd0467a3af897955b9`
  - `src/analysis/stability.py`: `d268753f…`
  - `src/analysis/clustering.py`: `7db7a5c0…`
  - `src/analysis/pre_clustering.py`: `44dfcb4d…`
  - `src/analysis/returns_correlation.py`: `935272d4…`
  - Python 3.14.2; numpy 2.5.5; pandas 3.1.1; scipy 1.18.1; scikit-learn 1.9.1.
- **Lệnh chạy:** `.venv\Scripts\python.exe -m src.analysis.benchmark_sensitivity --case <case>`
- **Tài liệu:**
  - `reports/P2B_MINIMAL_IMPLEMENTATION_SPEC_V2.md`
  - `reports/P2_RESEARCH_AND_IMPLEMENTATION_PLAN.md` (§7.2.1, §14.1)
  - `reports/P2A_FINAL_FOUR_CASE_COMPARATIVE_REPORT.md`
  - các báo cáo P1 resid (`reports/P1_PILOT_CLUSTERING_RESID_BEAR_2022_REPORT.md`, `reports/P1_PILOT_CLUSTERING_RESID_NORMAL_2024_REPORT.md`)

---

*Báo cáo tổng hợp P2-B V2. Không chạy lại pipeline, không gọi API, không đọc `.env`. Không thay đổi output, input, code hay báo cáo cũ.*
