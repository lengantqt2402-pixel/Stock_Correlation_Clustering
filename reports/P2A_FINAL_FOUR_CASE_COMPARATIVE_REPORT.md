# P2-A: Báo cáo tổng hợp cuối cùng bốn case — cấu trúc phân cụm và độ ổn định Bootstrap

- **Phạm vi:** `raw_bear_2022`, `raw_normal_2024`, `resid_bear_2022`, `resid_normal_2024`.
- **Loại tài liệu:** tổng hợp và đánh giá từ output và báo cáo đã có. Không chạy thêm phép tính phân cụm, Bootstrap hay case nào.
- **Ngày lập:** 28/11/2026.
- **Trạng thái:** đã áp dụng các chỉnh sửa theo Codex review (REVIEW PASS WITH CONDITIONS), chờ chủ dự án phê duyệt.

> **Quy ước trong báo cáo**
> - **[O] Quan sát:** số liệu đọc trực tiếp từ output. Mỗi số có nguồn ở Phụ lục B.
> - **[D] Diễn giải:** nhận định của người viết, có nêu lý do.
> - **[G] Giả thuyết:** điều cần kiểm tra thêm, chưa có bằng chứng trong P2-A.
> - Số liệu làm tròn 3–4 chữ số; giá trị gốc nằm trong các file nguồn.

---

## 1. Executive Summary

**Mục tiêu.** P2-A kiểm tra xem phân hoạch P1 (average linkage trên khoảng cách Pearson) có còn xuất hiện khi lấy mẫu lại các khối ngày trong cùng giai đoạn hay không. Câu hỏi được đặt ra cho bốn case: 2 nhánh dữ liệu (lợi suất gốc *raw* và phần dư sau khi loại VNINDEX *resid*) × 2 giai đoạn (Bear 2022 và Normal 2024). Trọng tâm là K = 8, đã định trước, và nhóm 12 ngân hàng lõi.

**Chất lượng kỹ thuật [O].**
- Cả bốn pilot có 300/300 replicate hợp lệ, 0 lỗi OLS, 0 vi phạm bất đẳng thức tam giác.
- Reference ID 0 trùng tuyệt đối với P1: sai lệch ρ và D bằng 0; nhãn K = 2…10 khớp 300/300.
- Replay trước công bố đạt ở cả bốn run.
- Mức kiểm chứng độc lập **không giống nhau** giữa các case (mục 10).

**Kết quả chính ở K = 8.**

| | Raw Bear 2022 | Raw Normal 2024 | Resid Bear 2022 | Resid Normal 2024 |
|---|---|---|---|---|
| Cấu trúc P1 [O] | 1 khối 293 mã + 7 singleton | 1 khối 285 mã + 7 nhóm 1–4 mã | Khối 251 + cụm 14 mã chứa lõi + 6 nhóm | Khối 238 + cụm 15 mã chứa lõi + 6 nhóm |
| Khối lớn (Jaccard) [O] | 0,972 `stable` | 0,935 `stable` | 0,756 `stable` | 0,776 `stable` |
| Cụm P1 chứa lõi (Jaccard) [O] | là chính khối 293 mã | là chính khối 285 mã | 14 mã: **0,562 `weak`** | 15 mã: **0,596 `weak`** |
| Lõi 12 ngân hàng [O] | `stable`* | `stable`* | **`pattern`** | **`pattern`** |

\* Ở hai case Raw, nhãn `stable` chỉ có nghĩa là 12 ngân hàng luôn nằm trong **khối thị trường gần 300 mã**. Nó **không** cho thấy một cụm ngân hàng riêng.

**Phát hiện quan trọng.**
1. **[O/D] Nhánh raw:** ở cả hai giai đoạn, phân hoạch chỉ ổn định ở cấp "một khối thị trường". Các nhóm nhỏ không tái hiện được, trừ một vài mã đi riêng ở Bear 2022.
2. **[O] Nhánh resid, cả hai giai đoạn:**
   - lõi 12 ngân hàng nằm trong một cụm nhỏ (trung vị 17–21 mã) có rất ít mã phi ngân hàng;
   - lõi đạt `pattern`; cụm P1 chứa lõi chỉ đạt `weak` ở K = 8.
3. **[O] Năm 2024, lõi kém gắn kết hơn năm 2022:**
   - cả 12 cùng cụm: 0,360 so với 0,567;
   - co-association tối thiểu: 0,537 so với 0,757;
   - số cặp ≥ 0,80: 42 so với 61.
4. **[O] Resid Normal 2024, K = 8:** Jaccard 0,596128, chỉ dưới ngưỡng 0,60 khoảng 0,5 sai số Monte Carlo. Phân loại chính thức vẫn là `weak`.
5. **[D] Không có kết quả nào trong P2-A đủ để kết luận về ý nghĩa kinh tế của nhóm.** Ổn định Bootstrap là điều kiện cần, chưa phải điều kiện đủ.

**Giới hạn chính** (mục 12):
- chỉ hai cửa sổ thời gian;
- một cấu hình (L = 6, B = 300, một seed);
- mẫu 300 mã chọn theo snapshot năm 2026, có thiên lệch sống sót và nhìn trước;
- VNINDEX chỉ đại diện tốt cho HOSE;
- ma trận tương quan không PSD;
- chưa có kiểm định thống kê giữa các case;
- mức kiểm chứng độc lập khác nhau giữa các case;
- Codex review sau pilot của `resid_normal_2024` đã hoàn tất (POST-PILOT REVIEW PASS WITH CONDITIONS), nhưng bản ghi lệnh review nằm ngoài dự án và **không có file báo cáo review trong dự án**.

---

## 2. Research Questions

1. **RQ1:** Ở K = 8 (và K = 2, 10 để đối chiếu), phân hoạch P1 của mỗi case ổn định đến mức nào khi lấy mẫu lại?
2. **RQ2:** Cụm nào bền, cụm nào tan rã, theo Jaccard và các khoảng phân loại đã định trước?
3. **RQ3:** Nhóm 12 ngân hàng lõi {ACB, BID, CTG, MBB, MSB, OCB, SHB, STB, TCB, TPB, VIB, VPB} có ổn định không, theo ngưỡng đã chốt trước?
4. **RQ4 (mô tả):** kết quả khác nhau thế nào giữa raw và resid trong cùng giai đoạn, và giữa Bear 2022 và Normal 2024 trong cùng nhánh?

P2-A **không** trả lời các câu hỏi sau: K nào "đúng"; nhóm nào có ý nghĩa kinh tế; hay residualization *gây ra* khác biệt (theo kế hoạch `P2_RESEARCH_AND_IMPLEMENTATION_PLAN.md` §1).

---

## 3. Methodology

| Thành phần | Thiết kế đã duyệt (giống nhau ở cả bốn case) | Nguồn |
|---|---|---|
| Lấy mẫu lại | **Moving Block Bootstrap (MBB) không vòng.** Mỗi replicate ghép ⌈T/L⌉ khối gồm L phiên **liên tiếp**, điểm bắt đầu lấy đều trong [0, T−L], rồi cắt về đúng T phiên | Kế hoạch §2.2, §3.2 |
| Khối ngày chung | **Cùng một** lịch ngày áp dụng cho cả 300 mã (và cho VNINDEX ở nhánh resid), để giữ cấu trúc tương quan chéo trong mỗi ngày. Ô thiếu và ngày lặp được giữ nguyên | Kế hoạch §3.2 |
| L, B | L = 6 (= round(T^(1/3)) với T = 214; với T = 250 cũng làm tròn ra 6), B = 300 | Kế hoạch §2.2 |
| Seed | 20261128 cho cả bốn case. Hai case raw normal và resid normal dùng **override** riêng (seed mặc định của kỳ 2024 trong code là 20261129) | `run_config.json`; `P2A_RAW_NORMAL_2024_CODE_REVIEW_REPORT.md`; `P2A_RESID_NORMAL_2024_IMPLEMENTATION_REPORT.md` |
| ID | Reference ID 0 = chỉ số đồng nhất, dùng để xác minh tái tạo P1, **nằm ngoài B**, không vào tổng hợp. Bootstrap ID 1–300 | Kế hoạch §3.3; `P2A_RAW_NORMAL_2024_ID_CONVENTION_RESOLUTION_REPORT.md` |
| Mỗi replicate | Nhánh resid ước lượng lại OLS α, β cho từng mã → Pearson pairwise-complete (≥ 60 phiên chung) → d = √(2(1−ρ)) → average linkage → `cut_tree` K = 2, 8, 10 | Kế hoạch §4–5 |
| ARI | Adjusted Rand Index giữa phân hoạch replicate và phân hoạch P1 **của chính case đó**. Chỉ mô tả | Kế hoạch §5.5 |
| Co-association | Tỷ lệ replicate mà hai mã nằm cùng cụm | §5.5 |
| Jaccard (Hennig) | Với mỗi cụm P1 R: J = max_c \|R∩c\|/\|R∪c\| (cho phép nhiều–một). Phân loại theo **trung bình J̄**, khoảng rời nhau: ≤ 0,50 `dissolved`; (0,50; 0,60) `weak`; [0,60; 0,75) `pattern`; ≥ 0,75 `stable`. Tính bằng số hữu tỉ chính xác | §5.5 |
| Tái hiện chính xác | Tỷ lệ replicate có một cụm **trùng đúng** tập thành viên của cụm P1 | tính từ `labels_k*.csv` |
| Lõi 12 ngân hàng (ngưỡng chốt trước tại K = 8) | **stable:** cả 12 cùng cụm ≥ 0,80 **và** trung vị tỷ phần lõi lớn nhất = 1 **và** ≥ 60/66 cặp có co-association ≥ 0,80. **pattern:** trung vị ≥ 0,75 **và** ≥ 33/66 cặp ≥ 0,60. Còn lại `not_stable` | §6 |
| Cụm chứa lõi (`bank_cluster`) | Cụm có nhiều mã lõi nhất; hòa thì chọn cụm có mã nhỏ nhất theo chữ cái. Áp dụng như nhau cho P1 và mọi replicate | §6 |
| Lỗi và cận | Không rút lại replicate lỗi; hủy run nếu số lỗi > 5% B. Mỗi kết luận tính ba lần (có điều kiện, cận xấu nhất, cận tốt nhất); hai cận khác phân loại thì ghi "không đủ cơ sở" | §5.3–5.4 |
| Tam giác | Chỉ mô tả, không loại replicate | §5.2 |

**K chính.** K = 8 được chốt **trước** khi chạy P2-A. K = 2 và K = 10 chỉ để đối chiếu độ nhạy (robustness). Báo cáo không đổi K chính dù một số kết quả ở K = 10 "đẹp" hơn.

**Giới hạn của thiết kế** [D]:
- MBB với L = 6 giả định phụ thuộc chuỗi thời gian ngắn (vài phiên);
- Bootstrap chỉ lấy mẫu lại **trong** giai đoạn, không nói gì về giai đoạn khác;
- độ ổn định đo **so với P1**, không đo "độ đúng";
- kết quả phụ thuộc phương pháp (Pearson, average linkage, K cố định), không chỉ phụ thuộc dữ liệu.

---

## 4. Data and Case Design

| | **Bear 2022** (06/01–15/11/2022, T = 214) | **Normal 2024** (02/01–31/12/2024, T = 250) |
|---|---|---|
| **Raw** (lợi suất log gốc) | `raw_bear_2022` | `raw_normal_2024` |
| **Residual** (phần dư OLS lên VNINDEX) | `resid_bear_2022` | `resid_normal_2024` |

- **Chung:**
  - 300 mã (HOSE 208, HNX 52, UPCOM 40), cùng danh sách, cùng thứ tự;
  - ngân hàng xác định theo ICB 8355 (snapshot universe SSI ngày 25/11/2026), gồm 24 mã. Danh sách này trùng với danh sách phân loại thủ công trong báo cáo P1 resid normal (đã đối chiếu trong `P2A_THREE_CASE_COMPARATIVE_SYNTHESIS_REPORT.md` §10).
- **Trong cùng giai đoạn [O]:**
  - raw và resid dùng **cùng ma trận lợi suất, cùng VNINDEX, cùng lịch lấy mẫu**: `day_indices.csv` trùng byte, SHA `fa4b2af9…` cho Bear và `ce0c25db…` cho Normal;
  - khác biệt duy nhất là bước OLS và phân hoạch P1 tham chiếu.
- **Giữa hai giai đoạn:** khác T, khác lịch lấy mẫu, khác mô hình thị trường (ước lượng riêng), khác ô thiếu (108 so với 93), và khác mức tương quan chung (ρ trung bình mọi cặp: raw 0,384 / 0,217; resid 0,080 / 0,041; nguồn: các báo cáo P1).
- Hai giai đoạn được gọi là "Bear" và "Normal" theo nhãn thiết kế của dự án. Đây là **hai cửa sổ quan sát**, không phải mẫu đại diện cho "mọi thị trường giảm" và "mọi thị trường bình thường".

---

## 5. P1 Clustering Results

| Chỉ số [O] | Raw Bear 2022 | Raw Normal 2024 | Resid Bear 2022 | Resid Normal 2024 |
|---|---|---|---|---|
| Cỡ cụm K = 2 | 299; 1 | 298; 2 | 296; 4 | 285; 15 |
| Cỡ cụm **K = 8** | 293; 1×7 | 285; 4; 3; 2; 2; 2; 1; 1 | 251; 14; 10; 7; 7; 5; 4; 2 | 238; 16; 15; 13; 8; 4; 4; 2 |
| Cỡ cụm K = 10 | 288; 3; 2; 1×7 | 285; 4; 2; 2; 2; 1×5 | 251; 14; 7; 7; 5; 4; 4; 4; 2; 2 | 215; 23; 16; 15; 8; 7; 6; 4; 4; 2 |
| Silhouette TB K = 2 / **8** / 10 | 0,218 / **0,131** / 0,125 | 0,101 / **0,068** / 0,062 | 0,070 / **0,039** / 0,031 | 0,054 / **0,010** / 0,011 |
| Số Silhouette âm K = 2 / **8** / 10 | 1 / **3** / 2 | 2 / **19** / 29 | 22 / **35** / 55 | 19 / **117** / 112 |
| Singleton ở K = 8 | 7 | 2 | 0 | 0 |
| Cophenetic correlation | 0,876 | 0,857 | 0,727 | 0,629 |

Nguồn: `diagnostics/silhouette_by_k.csv` và `reference/cophenetic.json` của từng run P1.

**Silhouette** đo mức một mã gần cụm của mình hơn cụm gần nhất, trong khoảng [−1, 1]. **Cophenetic correlation** đo mức cây phân cấp giữ lại khoảng cách gốc.

**Đọc bảng:**
- **[O]** Không case nào có Silhouette trung bình đạt 0,25, mức thường dùng làm ngưỡng "có cấu trúc đáng kể". Theo nguyên tắc của dự án, **K không được chọn theo Silhouette cao nhất**. Silhouette cao nhất ở K = 2 trong cả bốn case chủ yếu phản ánh một cụm rất lớn.
- **[O] Raw:**
  - "cụm" ngoài khối lớn là các mã có tương quan trung bình thấp nhất với thị trường;
  - năm 2024 có các nhóm nhỏ, nhưng tương quan nội bộ chỉ 0,015–0,267 (báo cáo P1 raw normal §6).
- **[O] Resid:**
  - cây cân đối hơn, không có singleton;
  - xuất hiện cụm chứa lõi ngân hàng: năm 2022 có 14 mã ở K = 8 (lõi + HDB + LPB); năm 2024 có 15 mã ở K = 2–10 (lõi + VCB + D2D + VC3).
- **[O] Tách biệt yếu:** độ tách biệt giảm dần từ raw sang resid và từ 2022 sang 2024. Silhouette giảm, số mã âm tăng; resid normal có 117/300 mã âm ở K = 8.
- **[D]** Silhouette giữa raw và resid **không so trực tiếp được hoàn toàn**, vì thang khoảng cách khác nhau (báo cáo P1 resid bear §4).
- **Mã ngoại lệ:** một số mã hay xuất hiện ngoài khối lớn ở nhiều case (theo các báo cáo P1), ví dụ BIG, CTF, KOS, MCH, SHI. Báo cáo này **không** suy ra ngành cho các nhóm phi ngân hàng (Vingroup, tiêu dùng…), vì P2-A chỉ có dữ liệu ngành đã kiểm chứng cho ngân hàng.

---

## 6. P2-A Bootstrap Results

### 6.1 Chất lượng Bootstrap

| [O] | Raw Bear | Raw Normal | Resid Bear | Resid Normal |
|---|---|---|---|---|
| B / L / seed | 300 / 6 / 20261128 | 300 / 6 / 20261128 | 300 / 6 / 20261128 | 300 / 6 / 20261128 |
| Hợp lệ / lỗi (lỗi OLS) | 300 / 0 (—) | 300 / 0 (—) | 300 / 0 (0) | 300 / 0 (0) |
| ID trong `replicates.csv`, `day_indices.csv` | 1–300 | 1–300 | 1–300 | 1–300 |
| Vi phạm tam giác (tol 1e−9) | 0 | 0 | 0 | 0 |
| Quan sát chung tối thiểu (mọi replicate) | 162 | 199 | 162 | 199 |
| Reference gate (ρ, D, nhãn K = 2…10, board) | đạt, sai lệch 0 | đạt, sai lệch 0 | đạt, sai lệch 0 | đạt, sai lệch 0 |

### 6.2 ARI (so với P1 của chính case)

| K | Raw Bear | Raw Normal | Resid Bear | Resid Normal |
|---:|---|---|---|---|
| 2 | 0,513 (trung vị 0,663) [−0,005; 1,000] | 0,136 (−0,004) [−0,010; 0,733] | 0,277 (0,279) [−0,021; 0,853] | 0,600 (0,628) [0,101; 0,923] |
| **8** | **0,549 (0,545) [0,315; 0,805]** | **0,431 (0,429) [0,210; 0,653]** | **0,426 (0,361) [0,159; 0,735]** | **0,426 (0,440) [0,181; 0,609]** |
| 10 | 0,616 (0,618) [0,399; 0,822] | 0,417 (0,415) [0,209; 0,617] | 0,388 (0,334) [0,177; 0,705] | 0,404 (0,421) [0,175; 0,581] |

Mỗi ô là trung bình (trung vị) [phân vị 2,5–97,5%]. Nguồn: `stability/ari_summary.csv`.

**Đọc bảng [D]:**
- ARI của mỗi case so với **một phân hoạch tham chiếu khác nhau**, nên **không** dùng để xếp hạng chất lượng bốn case.
- ARI cao hơn ở Raw Bear chủ yếu vì phân hoạch "một khối + singleton" dễ tái tạo.
- ARI K = 2 của Raw Normal có trung vị ≈ 0, trong khi Jaccard của khối lớn là 0,987. P1 chỉ tách 2 mã {MCH, SHI}, và **cặp này hiếm khi được tái hiện**: chỉ 4/300 replicate. Chỉ 82/300 replicate có cụm nhỏ gồm đúng 2 mã, và 78 trong số đó là một cặp khác cặp P1. Các replicate còn lại tách ra một cụm nhỏ có cỡ khác. Như vậy, ARI thấp phản ánh việc phép tách nhỏ của P1 hầu như không lặp lại, chứ **không** phải việc phần lớn replicate cùng tách ra một cặp cụ thể khác. Hai chỉ số ARI và Jaccard trả lời hai câu hỏi khác nhau.
- ARI K = 2 cao ở Resid Normal (0,600) phản ánh việc phép tách đầu tiên là cụm chứa lõi ngân hàng, và phép tách đó lặp lại khá thường xuyên.

### 6.3 Khối lớn và các cụm khác

| [O] | Raw Bear | Raw Normal | Resid Bear | Resid Normal |
|---|---|---|---|---|
| K = 8: cỡ khối P1 / J̄ / phân loại | 293 / 0,972 / `stable` | 285 / 0,935 / `stable` | 251 / 0,756 / `stable` | 238 / 0,776 / `stable` |
| K = 8: tái hiện chính xác khối | 0 | 0 | 0 | 0 |
| K = 8: tỷ phần cụm lớn nhất trong replicate, TB [2,5–97,5%] | 0,962 [0,943; 0,973] | 0,932 [0,890; 0,962] | 0,695 [0,525; 0,862] | 0,738 [0,462; 0,843] |
| K = 8: số cụm P1 nhỏ đạt ≥ `weak` / tổng cụm nhỏ | 5/7 (đều là singleton) | 0/7 | 1/7 (cụm chứa lõi) | 1/7 (cụm chứa lõi) |
| K = 2: J̄ khối lớn | 0,995 | 0,987 | 0,955 | 0,953 |
| K = 10: J̄ khối lớn / phân loại | 0,966 `stable` | 0,922 `stable` | 0,717 `pattern` | 0,714 `pattern` |

Nguồn: `jaccard_by_cluster_k*.csv`, `size_distribution_k*.csv`, `labels_k*.csv`.

**Đọc bảng [D]:**
- Jaccard cao của khối lớn ở hai case Raw gần như là **hệ quả cơ học của cỡ cụm**: hai tập chiếm 93–99% mẫu tất yếu giao nhau nhiều.
- Tỷ lệ tái hiện chính xác bằng 0 cho thấy thành phần khối thay đổi ở mọi replicate.
- Ở Raw Bear, 5/7 singleton đạt ≥ `weak`, trong đó KSF 0,771 và MCH 0,740. Đây là đặc điểm của **từng mã đi riêng**, không phải một nhóm.
- Ở cả bốn case, mọi cụm nhỏ nhiều mã ngoài cụm chứa lõi đều `dissolved`.

### 6.4 Lõi 12 ngân hàng và cụm chứa lõi

| [O] | K | Raw Bear | Raw Normal | Resid Bear | Resid Normal |
|---|---:|---|---|---|---|
| Cả 12 cùng cụm | 2 / **8** / 10 | 1 / **1** / 1 | 1 / **1** / 1 | 0,843 / **0,567** / 0,540 | 0,583 / **0,360** / 0,327 |
| Trung vị tỷ phần lõi lớn nhất | **8** | 1 | 1 | 1 | **11/12** |
| Số cặp (trên 66) có co-association ≥ 0,80 / ≥ 0,60 | **8** | 66 / 66 | 66 / 66 | 61 / 66 | **42 / 65** |
| Co-assoc 66 cặp: min / TB | **8** | 1 / 1 | 1 / 1 | 0,757 / 0,905 | 0,537 / 0,845 |
| Phân loại lõi (cond = worst = best = final) | 2 / **8** / 10 | stable / **stable** / stable | stable / **stable** / stable | stable / **pattern** / pattern | pattern / **pattern** / pattern |
| Cỡ cụm P1 chứa lõi | **8** | 293 | 285 | 14 | 15 |
| J̄ cụm P1 chứa lõi / phân loại | 2 | 0,995 | 0,987 | 0,955 (cụm 296 mã) | 0,508 `weak` |
| | **8** | 0,972 | 0,935 | **0,562 `weak`** | **0,596 `weak`** |
| | 10 | 0,966 | 0,922 | 0,608 `pattern` | 0,606 `pattern` |
| Tái hiện chính xác cụm P1 chứa lõi | **8** | 0 | 0 | 1/300 | 0 |
| Cỡ cụm chứa lõi trong replicate: trung vị [2,5–97,5%] | **8** | 289 [283; 292] | 280 [267; 289] | 21 [14; 211] | 17 [11; 29,5] |
| Mã phi ngân hàng trong cụm đó (trung vị) | **8** | 267 | 259 | 4 | 3 |
| Có cụm đúng bằng 12 mã lõi | **8** | 0 | 0 | 0 | 1/300 |

Nguồn: `bank/bank_core_summary.json`, `bank/bank_pairs_k*.csv`, `jaccard_by_cluster_k*.csv`, `bootstrap/replicates.csv` (cột `bank_cluster_size_k*`, `n_nonbank_in_bank_cluster_k*`).

Phân tích chi tiết ở mục 9.

---

## 7. Raw vs Residual Comparison

So sánh **trong cùng giai đoạn** (cùng R, cùng VNINDEX, cùng lịch lấy mẫu). Đây là hai cặp so sánh sạch nhất của thiết kế.

| [O] K = 8 | Bear: Raw → Resid | Normal: Raw → Resid |
|---|---|---|
| Cỡ khối P1 | 293 → 251 | 285 → 238 |
| Tỷ phần cụm lớn nhất trong replicate (TB) | 0,962 → 0,695 | 0,932 → 0,738 |
| Cụm chứa lõi trong replicate (trung vị) | 289 → 21 mã | 280 → 17 mã |
| Mã phi ngân hàng trong cụm đó (trung vị) | 267 → 4 | 259 → 3 |
| Cả 12 lõi cùng cụm | 1 → 0,567 | 1 → 0,360 |
| Phân loại lõi | stable → pattern | stable → pattern |
| ARI TB | 0,549 → 0,426 | 0,431 → 0,426 |

**Diễn giải [D]:**
- Khi loại thành phần VNINDEX (theo mô hình OLS một nhân tố), cấu trúc **thay đổi về hình dạng**: khối thị trường thu nhỏ, và lõi ngân hàng nằm trong một cụm nhỏ có rất ít mã phi ngân hàng.
- Đổi lại, các nhóm trở nên **kém ổn định hơn theo nghĩa "cùng cụm"**: tỷ lệ cả 12 cùng cụm giảm từ 1 xuống 0,36–0,57.
- Như vậy nhãn `stable` ở raw và `pattern` ở resid **không cùng nghĩa**:
  - ở raw, lõi "ổn định" vì luôn chìm trong khối chung;
  - ở resid, câu hỏi về một nhóm ngân hàng riêng mới thực sự được đặt ra, và câu trả lời là "có mẫu hình, chưa ổn định".
- Hướng thay đổi giống nhau ở cả hai giai đoạn.

**Không kết luận nhân quả.** Khác biệt trên được *quan sát* khi thay dữ liệu đầu vào, không phải *tác động* của residualization theo nghĩa nhân quả. Lý do:
- hai nhánh có phân hoạch P1 tham chiếu khác nhau;
- mô hình thị trường là một lựa chọn cụ thể (VNINDEX, OLS một nhân tố, hệ số tĩnh);
- **[G]** một phần cấu trúc phần dư có thể là hiệu ứng cơ học của việc dùng chỉ số tính theo vốn hóa (xem mục 9.5).

---

## 8. Bear vs Normal Comparison

### 8.1 Trong nhánh Raw

**[O]** Cả hai giai đoạn đều cho "một khối thị trường + các mã ngoại lệ" (khối P1 93–99%).
- Năm 2024: ARI thấp hơn ở K = 8 và 10 (0,431 so với 0,549; 0,417 so với 0,616); không cụm nhỏ nào tái hiện được (0/7 so với 5/7 ở 2022); Silhouette thấp hơn.
- **[D]** Hiện tượng "một khối" **không chỉ xảy ra ở giai đoạn giảm điểm**. Năm 2024, tương quan chung thấp hơn (0,217 so với 0,384, theo báo cáo P1) và ranh giới giữa khối và mã ngoại lệ mờ hơn. Đây là mô tả, không phải giải thích nhân quả.

### 8.2 Trong nhánh Residual

**[O]** Cả hai giai đoạn: lõi `pattern` ở K = 8 và 10; cụm P1 chứa lõi `weak` ở K = 8 và `pattern` ở K = 10. Năm 2024, lõi kém gắn kết hơn:

| [O] K = 8 | Resid Bear 2022 | Resid Normal 2024 |
|---|---:|---:|
| Cả 12 cùng cụm | 0,567 | 0,360 |
| Co-assoc 66 cặp: min / TB | 0,757 / 0,905 | 0,537 / 0,845 |
| Cặp ≥ 0,80 | 61 | 42 |
| Trung vị tỷ phần lõi lớn nhất | 1 | 11/12 |

- Khác biệt ở tỷ lệ "cả 12 cùng cụm" (0,207) lớn hơn nhiều so với sai số Monte Carlo của một tỷ lệ với n = 300 (≈ 0,03).
- Tuy vậy đây chỉ là **hai cửa sổ quan sát**, khác nhau ở nhiều mặt cùng lúc (T, lịch, mô hình thị trường, thành phần cụm P1). Chưa có kiểm định thống kê giữa hai case. **Không** quy được khác biệt cho riêng "trạng thái thị trường".
- **[O]** Báo cáo P1 resid normal (§7.3) cho thấy năm 2024 các ngân hàng tách thành hai nhóm: 7 ngân hàng nhỏ có tương quan nội bộ 0,194, còn 17 ngân hàng còn lại 0,119 (năm 2022: 0,200). Điều này khớp với việc lõi kém gắn kết hơn trong Bootstrap năm 2024.

---

## 9. Core 12 Banks Analysis

### 9.1 Bốn khái niệm cần tách biệt

| Khái niệm | Định nghĩa | Không đồng nghĩa với |
|---|---|---|
| **Cả 12 cùng cụm** | Trong một replicate, cả 12 mã lõi nằm trong **cùng một** cụm, bất kể cụm đó lớn đến đâu | việc tồn tại một cụm ngân hàng riêng |
| **Co-association từng cặp** | Tỷ lệ replicate mà hai mã lõi cùng cụm (66 cặp) | việc cả 12 mã cùng cụm một lúc |
| **Cụm chứa lõi** (`bank_cluster`) | Trong mỗi phân hoạch, cụm có nhiều mã lõi nhất | một "cụm ngân hàng": nó có thể chứa mã phi ngân hàng hoặc là cả khối thị trường |
| **Jaccard của cụm P1 chứa lõi** | Mức tái hiện **toàn bộ tập thành viên** của cụm P1 đó | độ ổn định của 12 mã lõi |

### 9.2 Thành phần cụm P1 chứa lõi ở K = 8 [O]

| Case | Cỡ | Thành phần |
|---|---:|---|
| Raw Bear 2022 | 293 | Khối thị trường |
| Raw Normal 2024 | 285 | Khối thị trường |
| Resid Bear 2022 | 14 | 12 lõi + **HDB, LPB** (đều là ngân hàng ICB 8355) |
| Resid Normal 2024 | 15 | 12 lõi + **VCB** (ngân hàng ICB) + **D2D, VC3** (**không phải ngân hàng**) |

- Cụm Resid Normal **không phải "cụm 15 ngân hàng"**: nó gồm 13 ngân hàng ICB và 2 mã phi ngân hàng.
- **11 ngân hàng ICB nằm ngoài cụm này:** ABB, BVB, EIB, HDB, KLB, LPB, NAB, NVB, SSB, VAB, VBB. Trong đó 8 mã (ABB, BVB, HDB, KLB, NAB, NVB, VAB, VBB) thuộc một cụm 16 mã khác ở K = 8; cụm này tan rã trong Bootstrap (J̄ 0,169).
- Hai năm có thành phần cụm P1 **khác nhau**, nên Jaccard "cụm P1 chứa lõi" giữa hai năm là so hai tập thành viên khác nhau.

Nguồn: `bank/bank_core_summary.json` (`p1_bank_cluster`); `jaccard_by_cluster_k8.csv`; báo cáo `P2A_PILOT_EXECUTION_RESID_NORMAL_2024_REPORT.md` §7.

### 9.3 Mã thường tách nhóm và mã hay đi cùng [O, K = 8]

- **Cặp lõi có co-association thấp nhất:**
  - Resid Bear: TPB–VIB 0,757; ACB–TPB 0,767; ACB–VIB 0,777; VIB–VPB 0,780.
  - Resid Normal: BID–SHB 0,537; SHB–VPB 0,623; BID–VPB 0,627; BID–OCB 0,630.
  - Các mã hay tách khỏi lõi **khác nhau giữa hai năm**: năm 2022 là TPB, VIB, ACB; năm 2024 là BID, SHB, OCB, VPB.
- **Mã ngoài lõi hay đi cùng lõi nhất:**
  - Resid Bear: LPB 0,967; HDB 0,900; BVB 0,760; ABB 0,677 (đều ICB 8355); ODE 0,503 (phi ngân hàng); VCB 0,460.
  - Resid Normal: VC3 0,443 (phi ngân hàng); BVB 0,430; NAB 0,413; HDB 0,373; VAB 0,370 (ICB 8355); D2D 0,330 (phi ngân hàng).
  - Ở cả hai, **không** mã phi ngân hàng nào luôn đi cùng lõi (tần suất 1,0). Ở hai case Raw có 216 (Bear) và 156 (Normal) mã phi ngân hàng như vậy.
- **Phân bố số mã lõi trong cụm chứa lõi** (12 / 11 / 10 / ≤ 9, trên 300 replicate):
  - Resid Bear: 170 / 98 / 18 / 14;
  - Resid Normal: 108 / 109 / 70 / 13.

### 9.4 Jaccard và giới hạn phân loại

- **Resid Normal 2024, K = 8:**
  - J̄ = **0,596128** (`45501036874724131/76327592243760000`), dưới ngưỡng 0,60, nên phân loại chính thức là **`weak`**;
  - J̄ ở K = 10 là 0,606361 (`pattern`); con số này **chỉ dùng để đối chiếu độ nhạy**, không thay kết quả K = 8.
  - Theo báo cáo pilot §5, độ lệch chuẩn của J theo replicate là 0,129, nên sai số Monte Carlo của trung bình là ≈ 0,007426. Khoảng cách tới ngưỡng (0,0039) chỉ khoảng 0,5 SE.
  - Sai số này chỉ mô tả độ bất định do số lần lấy mẫu lại hữu hạn (B = 300) khi ước lượng thống kê Bootstrap. Nó không đo toàn bộ độ bất định của quá trình thị trường, và không xác lập ý nghĩa thống kê giữa các giai đoạn.
  - **[D]** Với một seed và B = 300, ranh giới `weak`/`pattern` ở đây **không vững trước sai số lấy mẫu**. Dù vậy, sai số Monte Carlo **không** được dùng để đổi phân loại; quy tắc đã chốt được giữ nguyên.
- **Resid Bear 2022, K = 8:** J̄ = 0,561739 (`weak`), cách ngưỡng 0,60 rõ hơn. Ở K = 10: 0,608431 (`pattern`).
- **Ngưỡng phân loại lõi không xét cỡ cụm**, nên ở hai case Raw cho `stable` một cách cơ học (mục 7). Đây là giới hạn của bộ ngưỡng đã chốt, không phải lỗi tính toán. Ngưỡng **không** được sửa sau khi xem kết quả.
- **Độ nhạy của Resid Bear:** số cặp ≥ 0,80 là 61 ở K = 8 và 60 ở K = 10, sát mốc 60. Tuy vậy, tiêu chí khiến lõi không đạt `stable` là tỷ lệ "cả 12 cùng cụm" (0,567 so với ngưỡng 0,80), và khoảng cách này lớn hơn nhiều so với sai số.

### 9.5 Giả thuyết cần kiểm tra [G]

- Theo báo cáo P1 resid normal §7.4, nhiều ngân hàng vốn hóa lớn (VCB, BID, CTG, TCB, ACB, MBB) và VC3 có ρ phần dư trung bình âm nhất.
- Vì VNINDEX tính theo vốn hóa, một phần cấu trúc "cùng cụm" của các mã này có thể do **cách xây dựng phần dư**, không hoàn toàn do quan hệ kinh tế.
- Sự có mặt của D2D và VC3 trong cụm P1 năm 2024 phù hợp với giả thuyết "ghép vì cùng xa phần còn lại" mà báo cáo P1 nêu.
- P2-A **không** kiểm định giả thuyết này; đây là phạm vi dự kiến của P2-B.

---

## 10. Validation and Reproducibility

### 10.1 Mức bằng chứng theo case

| Thành phần | Raw Bear 2022 | Raw Normal 2024 | Resid Bear 2022 | Resid Normal 2024 |
|---|---|---|---|---|
| Code `stability.py` dùng khi chạy | `4ff34b72…` | `d0e79339…` | `533b5ad4…` | `d268753f…` |
| **(1) Pipeline tự kiểm tra:** reference gate + replay toàn bộ + cổng nội dung + checksum | Có | Có | Có | Có |
| **(2) Claude tính lại sau khi chạy** | Tính lại từ **nhãn** (ARI, co-assoc, Jaccard, phân loại) và sinh lại lịch. **Không** chạy lại replicate bằng cài đặt độc lập | Như cột Raw Bear, **cộng thêm** chạy lại 300 replicate bằng `pandas.corr` + **`scipy.linkage`** + sklearn ARI: phân hoạch khác 0/300 | Tính lại từ **nhãn** và sinh lại lịch (như Raw Bear) | Như cột Raw Normal, **nhưng** OLS công thức đóng, **UPGMA tự viết** và ARI tự tính: phân hoạch khác 0/300, sai số dấu phẩy động ≈ 1e−15 |
| **(3) Codex review sau pilot** | Có: PILOT REVIEW BLOCKERS: NO. Sandbox không đọc được run folder | Có: NO, với 4 điểm không chặn đã sửa. Sandbox không đọc được run folder | **Không ghi nhận** trong báo cáo thực thi | Đã hoàn tất: **POST-PILOT REVIEW PASS WITH CONDITIONS**. Bản ghi lệnh review nằm **ngoài dự án**; **không** có file báo cáo review trong dự án |
| **(4) Snapshot toàn dự án trước/sau** | Không; chỉ kiểm tra hash có phạm vi (7 pin, 15 file P1, 33 file pilot resid) | Có (19.539 file, gồm cả `.venv`) | Không; báo cáo ghi rõ chưa có | Có (3.393 → 3.426 file) |
| Thành phần vẫn dùng chung code dự án | `load_inputs`, `mbb_indices` | `load_inputs`, `mbb_indices`, `scipy` linkage | `load_inputs`, `mbb_indices` | `load_inputs`, `mbb_indices` |

Nguồn: các báo cáo thực thi tương ứng; `P2A_RAW_NORMAL_2024_PILOT_EXECUTION_REPORT.md` §10, §13; `P2A_PILOT_EXECUTION_RESID_NORMAL_2024_REPORT.md` §8, §10.

**[D]** Bốn case **không** được kiểm chứng ở cùng một mức:
- Resid Normal có kiểm chứng độc lập sâu nhất. Codex review sau pilot đã hoàn tất (PASS WITH CONDITIONS), nhưng chỉ có bản ghi lệnh ngoài dự án, không có file báo cáo review trong dự án.
- Resid Bear có ít bằng chứng sau khi chạy nhất: không có tính lại replicate độc lập, không có Codex review sau pilot, không có snapshot toàn dự án.
- Bước replay (1) dùng **cùng code** với lần tính chính, nên nó chứng minh tính **tái lập và toàn vẹn**, không chứng minh tính **đúng** của thuật toán.

### 10.2 Code, test và review trước pilot

- **Code:**
  - Code P2-A qua 5 vòng Codex review trước khi chạy pilot đầu tiên (`P2A_IMPLEMENTATION_AND_CODE_REVIEW_REPORT.md`, CODE BLOCKERS: NO).
  - Mỗi lần mở rộng case đều có review riêng: raw bear (code review YES vì thiếu bằng chứng chạy, sau đó validation READY); raw normal (code review NO; ID review NO); resid normal (review độc lập của Claude: PASS WITH CONDITIONS, chỉ có trong hội thoại).
  - Thay đổi giữa bốn phiên bản `stability.py` được ghi là chỉ gồm allowlist và seed override, kiểm tra bằng cách đảo ngược trong bộ nhớ và tái tạo đúng SHA cũ. Lần đảo ngược `d268753f → d0e79339` đã được Claude xác minh trực tiếp; hai lần trước dựa trên báo cáo code review tương ứng.
- **Test:**
  - Lần chạy gần nhất (review resid normal): 426 passed, 0 failed, 0 skipped trên `test_stability`, `test_pre_clustering`, `test_clustering`; 2 test biên được bỏ chọn có chủ đích.
  - Test biên 15/300 (công bố) và 16/300 (hủy): 4/4 passed trên dữ liệu toy, có guard chặn truy cập dữ liệu thật (`P2A_RESID_NORMAL_2024_BOUNDARY_TEST_REPORT.md`).
  - Báo cáo triển khai của Codex ghi 456 passed / 98 skipped. Các skip là do bộ chặn của Codex, không phải do repo.

### 10.3 SHA-256 quan trọng

Xem Phụ lục C.

---

## 11. Research Interpretation

| Tầng | Câu hỏi | Bằng chứng P2-A | Mức kết luận |
|---|---|---|---|
| **1. Cấu trúc phân cụm** | P1 cho ra cách chia nào? | Raw: một khối + mã lẻ. Resid: khối nhỏ hơn + cụm chứa lõi ngân hàng + nhiều nhóm nhỏ. Silhouette rất thấp ở mọi case | **[O]** Mô tả chắc chắn, vì tái tạo tuyệt đối. Tách biệt thống kê yếu |
| **2. Độ ổn định Bootstrap** | Cách chia có lặp lại khi lấy mẫu lại không? | Khối lớn `stable` ở raw (cơ học). Lõi `pattern` ở resid cả hai năm. Cụm P1 chứa lõi `weak` (K = 8). Các cụm nhỏ khác `dissolved` | **[O]** Có bằng chứng ổn định cho khối lớn; **chỉ báo** (chưa ổn định) cho nhóm ngân hàng ở nhánh resid; không có bằng chứng cho các nhóm khác |
| **3. Ý nghĩa kinh tế** | Nhóm có phản ánh quan hệ kinh tế thật không? | Gián tiếp: các mã ngoài lõi hay đi cùng lõi phần lớn là ngân hàng ICB; cụm chứa lõi có ít mã phi ngân hàng; lặp lại ở hai năm. Ngược lại: D2D, VC3 trong cụm 2024; giả thuyết hiệu ứng cơ học; Silhouette thấp | **[D] Chưa thể kết luận.** P2-A không được thiết kế để trả lời tầng này |

**Về ngành nghề:** chỉ nhóm ngân hàng có phân loại ngành đã kiểm chứng (ICB 8355). Các nhãn như "Vingroup", "tiêu dùng", "dầu khí" xuất hiện trong báo cáo P1 là quan sát bằng mắt theo mã cổ phiếu. Báo cáo này **không** dùng chúng để kết luận.

---

## 12. Limitations

1. **Chọn mẫu.** 300 mã được chọn theo một proxy thanh khoản tính trên 250 phiên tới ngày 25/11/2026 (`300_STOCK_SELECTION_REPORT.md`). Điều này gây **thiên lệch sống sót và nhìn trước** cho các cửa sổ 2022 và 2024. Mẫu không đại diện toàn thị trường. Nhãn sàn và ICB là snapshot năm 2026.
2. **Biến thị trường.** VNINDEX là chỉ số HOSE gia quyền vốn hóa. Năm 2024, R² trung vị của UPCOM chỉ 0,05 (`PRE_CLUSTERING_FINAL_REPORT.md` §2, §9). Phần dư vì vậy loại nhân tố chung "kiểu HOSE" nhiều hơn, và vẫn còn một nhân tố chung lớn.
3. **Mô hình một nhân tố, hệ số tĩnh** trong mỗi giai đoạn. Không có nhân tố ngành hay quy mô.
4. **Tương quan pairwise-complete:** cả 8 ma trận đều **không PSD** (17–23 trị riêng âm). Khoảng cách vẫn hợp lệ cho average linkage (0 vi phạm tam giác), nhưng không nhúng được vào không gian Euclid.
5. **T < N:** 214–250 phiên cho 44.850 hệ số, nên ước lượng cặp có nhiễu cao.
6. **Bootstrap:** chỉ một cấu hình (MBB, L = 6, B = 300, một seed). Chưa có độ nhạy theo L, B hay seed.
   - Sai số Monte Carlo ≈ 0,01–0,03 cho tỷ lệ và ≈ 0,007426 cho J̄ của cụm chứa lõi (Resid Normal, K = 8).
   - Sai số Monte Carlo chỉ mô tả **độ bất định do số lần lấy mẫu lại hữu hạn** khi ước lượng một thống kê Bootstrap. Nó **không** đo toàn bộ độ bất định của quá trình thị trường thực, và **không** xác lập ý nghĩa thống kê của khác biệt giữa các giai đoạn hay các case.
7. **Chỉ hai cửa sổ thời gian.** Không khái quát được thành quy luật "Bear" hay "Normal".
8. **Không có kiểm định thống kê giữa các case.** Mọi so sánh giữa case đều là mô tả.
9. **Chỉ số:**
   - ARI không cùng chuẩn giữa các case;
   - Jaccard của cụm rất lớn gần như tự động cao;
   - Jaccard của singleton chỉ đo việc mã đó tiếp tục đi riêng;
   - ngưỡng lõi không xét cỡ cụm;
   - ngưỡng lõi chỉ chốt cho K = 8.
10. **Kiểm chứng không đồng đều** (mục 10.1):
    - replay dùng cùng code;
    - chỉ hai case Normal được tính lại replicate bằng cài đặt khác (trong đó chỉ Resid Normal có linkage tự viết);
    - `load_inputs` và `mbb_indices` dùng chung ở mọi lần kiểm chứng;
    - các Codex review sau pilot của hai case Raw không đọc được trực tiếp run folder;
    - Resid Bear chưa có Codex review sau pilot;
    - Codex review sau pilot của Resid Normal đã hoàn tất (POST-PILOT REVIEW PASS WITH CONDITIONS), nhưng bản ghi lệnh review nằm ngoài dự án và không có file báo cáo review trong dự án.
11. **Các hạn chế khác từ nguồn:**
    - giá điều chỉnh và đơn vị giá chưa được xác minh hoàn toàn (`PRE_CLUSTERING_FINAL_REPORT.md` §9);
    - chưa chạy Spearman hay complete linkage;
    - phạm vi K = 2–10 đã chốt từ trước, nên cấu trúc ngành nhìn thấy trên dendrogram ở K > 10 chưa được định lượng.
12. **Xử lý dữ liệu lợi suất đầu vào** (`RETURN_AND_CORRELATION_ANALYSIS_REPORT.md` §4):
    - Các lợi suất cực trị bị gắn cờ (`flag_abs_simple_gt_16`, `flag_robust_z`, `flag_board_band`) **vẫn được giữ** trong phân tích chính. Chúng chỉ được gắn cờ, **không** bị xóa và **không** winsorize. Pearson nhạy với giá trị cực trị.
    - Lợi suất tại phiên t được tính so với **phiên liền trước trên lịch VNINDEX**. Nếu một mã không có dữ liệu ở phiên liền trước đó (`NO_PREV_CLOSE`), lợi suất tương ứng **để trống**.
    - Pipeline **không nối qua khoảng trống** và **không điền** lợi suất thiếu (không nội suy, không ffill/bfill, không thay bằng 0). Các ô thiếu được giữ nguyên qua Bootstrap; Pearson pairwise-complete chỉ dùng các phiên mà cả hai mã cùng có dữ liệu.

---

## 13. Final Conclusions

1. **Có bằng chứng về nhóm ổn định không?**
   - Có, nhưng chỉ ở cấp **khối thị trường lớn** của nhánh raw (và khối lớn của nhánh resid ở K = 8). Đây là ổn định của "phần lớn cổ phiếu đi cùng nhau", không phải của một nhóm cổ phiếu cụ thể.
   - Ngoài khối lớn và các mã đi riêng ở Raw Bear, **không** cụm nhỏ nào đạt `stable`.
2. **Raw và Residual khác nhau thế nào?**
   - Trong cùng giai đoạn và cùng lịch lấy mẫu, nhánh resid cho khối nhỏ hơn và biến động hơn; lõi ngân hàng nằm trong một cụm nhỏ có ít mã phi ngân hàng.
   - Đổi lại, tỷ lệ "cùng cụm" thấp hơn.
   - Đây là khác biệt **mô tả**, xuất hiện ở cả hai năm; không phải tác động nhân quả đã được kiểm định.
3. **Nhóm ngân hàng có ổn định không?**
   - Theo ngưỡng đã chốt, ở nhánh resid: **lõi 12 ngân hàng có mẫu hình (`pattern`) nhưng chưa ổn định**. Cụm P1 chứa lõi chỉ `weak` ở K = 8 trong cả hai năm; năm 2024 sát ngưỡng `pattern`.
   - Năm 2024, lõi kém gắn kết hơn năm 2022.
   - Nhãn `stable` ở nhánh raw **không** được dùng làm bằng chứng cho một nhóm ngân hàng.
4. **Có thể kết luận:**
   - P1 của cả bốn case được tái tạo tuyệt đối;
   - phân hoạch K = 8 chỉ tái hiện một phần (ARI TB 0,43–0,55, không cùng chuẩn);
   - lõi ngân hàng có xu hướng cùng cụm lặp lại ở nhánh resid.

   **Không thể kết luận:**
   - nhóm ngân hàng có ý nghĩa kinh tế;
   - khác biệt raw/resid hay Bear/Normal có nguyên nhân cụ thể nào;
   - kết quả còn đúng với L, B, seed hay giai đoạn khác.

---

## 14. Next Steps

Đây chỉ là đề xuất. Mỗi mục cần chủ dự án phê duyệt riêng; báo cáo này **không** phê duyệt giai đoạn nào.

1. **Lưu trữ và bổ sung review:**
   - Codex review sau pilot của `resid_normal_2024` đã hoàn tất (POST-PILOT REVIEW PASS WITH CONDITIONS), nhưng chỉ có bản ghi lệnh ngoài dự án. Nếu cần lưu vết, có thể lưu kết quả review vào `reports/` khi chủ dự án phê duyệt.
   - Có thể bổ sung review sau pilot cho `resid_bear_2022`; việc này không cần chạy lại pilot.
2. **P2-B (độ nhạy theo benchmark):** kiểm tra giả thuyết hiệu ứng cơ học ở mục 9.5. Cần giải quyết BL13 (quy tắc độ phủ) trước khi thực thi.
3. **Độ nhạy cấu hình Bootstrap:** thử các giá trị L khác, nhiều seed, hoặc tăng B, đặc biệt cho kết luận sát ngưỡng ở Resid Normal K = 8. Kế hoạch hiện tại để các mục này ngoài P2.
4. **Kiểm chứng đồng đều hơn:** tính lại replicate bằng cài đặt độc lập cho hai case Bear.
5. Nếu cần diễn giải các nhóm phi ngân hàng: bổ sung dữ liệu ngành chính thức đã kiểm chứng (cần duyệt nguồn).

---

## Appendix

### A. Bảng số liệu chi tiết bổ sung [O]

| Chỉ số | K | Raw Bear | Raw Normal | Resid Bear | Resid Normal |
|---|---:|---|---|---|---|
| Phân vị 2,5–97,5% cỡ cụm chứa lõi | 2 | [296; 299] | [293,5; 299] | [18; 299] | [14; 296,5] |
| | 10 | [279; 289] | [257; 284] | [13,5; 199,5] | [11; 26,5] |
| Singleton TB / replicate | 8 | 3,98 | 1,60 | 0,32 | 0,14 |
| Silhouette TB trong replicate (mô tả) | 8 | 0,127 | 0,059 | 0,036 | 0,011 |
| Co-assoc 66 cặp: min / TB / max | 2 | 1/1/1 | 1/1/1 | 0,917 / 0,969 / 1 | 0,750 / 0,918 / 0,997 |
| | 10 | 1/1/1 | 1/1/1 | 0,740 / 0,897 / 0,997 | 0,500 / 0,833 / 0,993 |
| Cặp ≥ 0,80 / ≥ 0,60 | 2 | 66/66 | 66/66 | 66/66 | 63/66 |
| | 10 | 66/66 | 66/66 | 60/66 | 42/64 |
| Tái hiện chính xác khối lớn | 2 | 0,270 | 0,013 | 0,003 | 0 |

### B. Bảng nguồn đối chiếu

Ký hiệu đường dẫn:
- `S:` = `data/processed/stability_<case>_B300_L6_<ts>/`
- `P1:` = `data/processed/clustering_pilot_<case>_<ts>/`

"Đã đối chiếu" nghĩa là đã đọc lại trực tiếp từ file output trong phiên này (script chỉ đọc `scratchpad/final4/extract4.py`) và khớp với báo cáo thực thi tương ứng ở độ chính xác được báo cáo.

| Chỉ số | Case | Giá trị | File nguồn | Trường hoặc cột | Trạng thái |
|---|---|---|---|---|---|
| B, L, seed, T, n_symbols, ngày | cả 4 | 300, 6, 20261128; T 214/250/214/250; 300 | `S:metadata/run_config.json` | `B, L, seed, T, n_symbols, dates_first_last` | Đã đối chiếu |
| n_valid / n_failed | cả 4 | 300 / 0 | `S:metadata/run_config.json`, `S:bootstrap/replicates.csv` | `n_valid, n_failed`; `status` | Đã đối chiếu |
| Lỗi OLS | resid × 2 | 0 | `S:bootstrap/replicates.csv` | `failure_reason` | Đã đối chiếu |
| ID 1–300 | cả 4 | 1–300 | `replicates.csv`, `day_indices.csv` | `replicate` | Đã đối chiếu |
| Tam giác | cả 4 | 0 | `S:stability/triangle_summary.csv` | `share_with_violation, n_tri_viol_max, tri_max_excess_max` | Đã đối chiếu |
| Quan sát chung tối thiểu | cả 4 | 162/199/162/199 | `S:bootstrap/replicates.csv` | `n_min_pair_obs` (min) | Đã đối chiếu |
| Reference gate | cả 4 | ρ, D, nhãn, board đều đúng; sai lệch 0 | `S:reference/reference_check.json` | tất cả các trường | Đã đối chiếu |
| Lịch trùng byte | Bear ×2; Normal ×2 | `fa4b2af9…`; `ce0c25db…` | `S:bootstrap/day_indices.csv` | SHA-256 | Đã đối chiếu |
| Cỡ cụm, Silhouette, số âm P1 | cả 4 | mục 5 | `P1:diagnostics/silhouette_by_k.csv` | `sizes_desc, silhouette_mean, n_negative_silhouette, n_singletons` | Đã đối chiếu |
| Cophenetic | cả 4 | 0,876/0,857/0,727/0,629 | `P1:reference/cophenetic.json` | `cophenetic_correlation` | Đã đối chiếu |
| ρ trung bình mọi cặp | cả 4 | 0,384/0,217/0,080/0,041 | Các báo cáo P1 | §1/§7/§8 | **Chỉ từ báo cáo**, chưa đọc lại ma trận |
| ARI | cả 4 × 3 K | mục 6.2 | `S:stability/ari_summary.csv` | `mean, median, q0.025, q0.975` | Đã đối chiếu |
| Jaccard từng cụm | cả 4 × 3 K | mục 6.3, 6.4 | `S:stability/jaccard_by_cluster_k*.csv` | `jbar_cond, jbar_cond_exact, final` | Đã đối chiếu |
| Tái hiện chính xác | cả 4 | mục 6.3, 6.4, A | `S:bootstrap/labels_k*.csv` | tính từ nhãn | Đã đối chiếu (tính trong phiên này) |
| Tỷ phần cụm lớn nhất, singleton, Silhouette replicate | cả 4 | mục 6.3, A | `S:stability/size_distribution_k*.csv` | `largest_share, n_singletons, silhouette_mean` | Đã đối chiếu |
| Cả 12 cùng cụm, trung vị tỷ phần, số cặp, phân loại | cả 4 × 3 K | mục 6.4 | `S:bank/bank_core_summary.json` | `by_k.<K>.cond_*, class_*, final` | Đã đối chiếu |
| Co-assoc 66 cặp, cặp thấp nhất | cả 4 | mục 6.4, 9.3 | `S:bank/bank_pairs_k*.csv` | `p_cond` | Đã đối chiếu |
| Cỡ cụm chứa lõi; mã phi ngân hàng | cả 4 | mục 6.4, A | `S:bootstrap/replicates.csv` | `bank_cluster_size_k*, n_nonbank_in_bank_cluster_k*` | Đã đối chiếu |
| Intruder; số mã phi ngân hàng tần suất 1 | cả 4 | mục 9.3 | `S:bank/bank_intruders_k*.csv` | `freq_in_bank_cluster, is_icb_bank` | Đã đối chiếu |
| Thành phần cụm P1 chứa lõi | resid × 2 | 14 / 15 mã | `S:bank/bank_core_summary.json` | `p1_bank_cluster` | Đã đối chiếu |
| Histogram số mã lõi | resid × 2 | mục 9.3 | `S:bank/bank_core_summary.json` | `core_max_count_hist_cond` | Đã đối chiếu |
| SE Monte Carlo của J̄ | Resid Normal | ≈ 0,007426 (báo cáo pilot làm tròn 0,0074) | `P2A_PILOT_EXECUTION_RESID_NORMAL_2024_REPORT.md` §5; Codex post-pilot review | tính từ `labels_k8.csv` | Từ báo cáo pilot và Codex review; không tính lại trong phiên này |
| Trung vị ARI K = 8 | Resid Bear | 0,3614708911 (làm tròn 0,361) | `S:stability/ari_summary.csv` | `median` | Đã sửa theo Codex review (bản nháp trước ghi nhầm 0,362) |
| Cặp P1 {MCH, SHI} ở K = 2 | Raw Normal | tái hiện 4/300; 82/300 replicate có cụm nhỏ 2 mã, 78 trong đó là cặp khác | `S:bootstrap/labels_k2.csv` | tính từ nhãn | Theo Codex review (đã xác minh độc lập phía Codex); không tính lại trong phiên này |
| Tương quan nội bộ 7 và 17 ngân hàng | Resid × 2 | 0,194 / 0,119 (2024); 0,185 / 0,200 (2022) | `P1_PILOT_CLUSTERING_RESID_NORMAL_2024_REPORT.md` §7.3 | | **Chỉ từ báo cáo** |
| Mức kiểm chứng, review, snapshot | cả 4 | mục 10.1 | các báo cáo thực thi, validation, review | | Từ báo cáo; riêng Resid Normal và Raw Normal do Claude thực hiện trực tiếp |
| SHA manifest, SHA256SUMS | cả 4 | Phụ lục C | `S:manifest.json`, `S:SHA256SUMS.txt` | SHA-256 | Đã đối chiếu |

**Điểm khác biệt hoặc cần lưu ý giữa các nguồn:**
1. `P2A_RESID_NORMAL_2024_ID_CONVENTION_RESOLUTION_REPORT.md` (có trong danh sách nguồn của yêu cầu) **không tồn tại**. Quy ước ID được giải quyết trong `P2A_RAW_NORMAL_2024_ID_CONVENTION_RESOLUTION_REPORT.md` và áp dụng chung.
2. Codex post-pilot review cho `resid_normal_2024` đã hoàn tất (POST-PILOT REVIEW PASS WITH CONDITIONS). Bản ghi lệnh review nằm ngoài dự án; không tìm thấy file báo cáo review trong dự án.
3. Báo cáo thực thi resid bear có tên `P2A_PILOT_EXECUTION_REPORT.md`. Báo cáo raw bear có tên `P2A_RAW_BEAR_2022_PILOT_EXECUTION_REPORT.md`, không phải `P2A_PILOT_EXECUTION_REPORT.md`.
4. Seed mặc định kỳ 2024 trong code là 20261129 (`P2A_REMAINING_CASES_READINESS_REPORT.md`), nhưng hai case Normal **thực tế chạy với 20261128** (override đã duyệt). Không mâu thuẫn về số liệu.
5. Không phát hiện số liệu nào trong các báo cáo thực thi mâu thuẫn với output.

### C. Run folders và SHA-256

| Case | Run P1 | Run P2-A | `manifest.json` | `SHA256SUMS.txt` | Số file |
|---|---|---|---|---|---:|
| raw_bear_2022 | `clustering_pilot_raw_bear_2022_20261128T044548_452420Z` | `stability_raw_bear_2022_B300_L6_20261128T130606_128133Z` | `d1c9138a…5cb8` | `f97e2d8a…340f` | 32 |
| raw_normal_2024 | `clustering_pilot_raw_normal_2024_20261128T060226_949785Z` | `stability_raw_normal_2024_B300_L6_20261128T135412_048246Z` | `1359918d…b0a3` | `af602ff9…3317` | 32 |
| resid_bear_2022 | `clustering_pilot_resid_bear_2022_20261128T061201_298457Z` | `stability_resid_bear_2022_B300_L6_20261128T121525_182047Z` | `dc3bb276…911b` | `354e37c8…3e1` | 33 |
| resid_normal_2024 | `clustering_pilot_resid_normal_2024_20261128T062135_264555Z` | `stability_resid_normal_2024_B300_L6_20261128T144251_926592Z` | `fb41fa4a…6064` | `3560866d…6613` | 33 |

Code hiện tại:
- `stability.py` `d268753f9430d3334c863ba76b85032b0f42f6b7e654a12a5d60be61ab379f5f`
- `clustering.py` `7db7a5c052fe96124a3fcae92d3bb708de434f220ce9a267daf06109b3f6068f`
- `pre_clustering.py` `44dfcb4daa0106f5f30c7e94016f54051a3c601a54832c1e5382731dbad9159e`

### D. Glossary

| Thuật ngữ | Giải thích |
|---|---|
| **Raw / Residual (resid, market-adjusted)** | Lợi suất log gốc / phần dư sau hồi quy OLS lợi suất từng mã lên lợi suất VNINDEX |
| **MBB (Moving Block Bootstrap)** | Lấy mẫu lại theo khối phiên liên tiếp để giữ phụ thuộc chuỗi thời gian ngắn hạn |
| **Replicate** | Một lần lấy mẫu lại và phân cụm lại. Reference ID 0 = dữ liệu gốc; ID 1–300 = Bootstrap |
| **Average linkage** | Phân cụm phân cấp, khoảng cách giữa hai cụm là trung bình khoảng cách mọi cặp |
| **ARI** | Adjusted Rand Index: độ tương đồng giữa hai phân hoạch, đã hiệu chỉnh theo ngẫu nhiên (1 = trùng hoàn toàn, ≈ 0 = như ngẫu nhiên) |
| **Co-association** | Tỷ lệ replicate mà hai mã nằm cùng cụm |
| **Jaccard (Hennig)** | Với một cụm tham chiếu, \|giao\|/\|hợp\| lớn nhất với một cụm của replicate; lấy trung bình qua các replicate |
| **Tái hiện chính xác** | Replicate có một cụm trùng đúng tập thành viên của cụm tham chiếu |
| **Cụm chứa lõi (`bank_cluster`)** | Cụm có nhiều mã trong 12 ngân hàng lõi nhất |
| **stable / pattern / weak / dissolved** | Các mức phân loại Jaccard theo khoảng rời nhau. Với lõi ngân hàng dùng stable / pattern / not_stable theo ngưỡng chốt trước |
| **Sai số Monte Carlo** | Độ bất định của một ước lượng Bootstrap do số replicate hữu hạn (B = 300) |
| **PSD** | Ma trận nửa xác định dương. Ma trận tương quan pairwise-complete có thể vi phạm tính chất này |
| **ICB 8355** | Mã ngành "Ngân hàng" trong phân loại ICB (snapshot SSI 25/11/2026) |

---

**CODEX CORRECTIONS APPLIED — AWAITING OWNER APPROVAL**
