# Stock_Correlation_Clustering

**Phân cụm cổ phiếu Việt Nam theo tương quan lợi suất**

> Trạng thái: **Giai đoạn 0 — Khảo sát & chuẩn bị** (chưa thu thập/xử lý dữ liệu).
> Xem báo cáo khảo sát: [reports/PROJECT_INITIAL_ASSESSMENT.md](reports/PROJECT_INITIAL_ASSESSMENT.md)

---

## 1. Mục tiêu

Nhóm các cổ phiếu "hay biến động cùng nhau" dựa trên **tương quan lợi suất ngày**, rồi so sánh các nhóm này với cách chia truyền thống theo **sàn niêm yết** (HOSE / HNX / UPCoM).

### Câu hỏi nghiên cứu
1. Khi phân cụm cổ phiếu theo tương quan lợi suất ngày, các nhóm thu được khác gì so với chia theo sàn?
2. Thành phần các nhóm thay đổi thế nào trong giai đoạn thị trường giảm mạnh?

### Quy mô dự kiến
| Hạng mục | Giá trị |
|---|---|
| Vũ trụ toàn thị trường | ~1.500–1.600 mã |
| Mẫu phân tích | ~300 mã thanh khoản cao nhất |
| Số cặp tương quan | 300 × 299 / 2 = **44.850 cặp** |
| Giai đoạn so sánh | 1 giai đoạn bình thường vs 1 giai đoạn giảm mạnh |

## 2. Giải thích ngắn các khái niệm (cho người mới)

- **Nến ngày (OHLCV)**: mỗi phiên có giá Mở cửa (Open), Cao nhất (High), Thấp nhất (Low), Đóng cửa (Close) và Khối lượng (Volume).
- **Lợi suất ngày**: phần trăm thay đổi giá đóng cửa so với hôm trước. Dùng dạng log: `r_t = ln(P_t / P_{t-1})`.
- **Tương quan (Pearson)**: số từ −1 đến +1 cho biết hai mã có tăng/giảm cùng lúc không. +1 = luôn cùng chiều.
- **Khoảng cách tương quan**: `d = sqrt(2 × (1 − ρ))` — biến tương quan thành "khoảng cách" để thuật toán phân cụm dùng được (tương quan cao → gần nhau).
- **Phân cụm phân cấp (hierarchical clustering)**: gộp dần các mã gần nhau nhất thành cây (dendrogram), rồi "cắt" cây thành K nhóm.
- **So sánh hai cách chia nhóm**: dùng chỉ số **ARI** (Adjusted Rand Index) / **NMI** — bằng 0 nghĩa là hai cách chia gần như không liên quan, bằng 1 là trùng khớp.
- **Giá điều chỉnh**: giá đã được hiệu chỉnh cho cổ tức, chia tách cổ phiếu. Nếu không điều chỉnh, ngày chia tách sẽ tạo ra "lợi suất giả" rất lớn.

## 3. Cấu trúc thư mục

```
Stock_Correlation_Clustering/
├── data/
│   ├── raw/          # Dữ liệu gốc, CHỈ ĐỌC, không bao giờ sửa (kèm checksum, nguồn, ngày lấy)
│   ├── interim/      # Dữ liệu trung gian (đã ghép, lọc, chuẩn hoá đơn vị)
│   ├── processed/    # Dữ liệu sẵn sàng phân tích (ma trận lợi suất, ma trận tương quan)
│   ├── reference/    # Bảng tra cứu: mã ↔ sàn, ngành, lịch giao dịch, định nghĩa giai đoạn
│   └── external/     # Dữ liệu bên thứ ba bổ sung (VN-Index, ...)
├── notebooks/        # Notebook khám phá, đánh số 01_, 02_, ...
├── src/
│   ├── data/         # Code nạp/kiểm tra/làm sạch dữ liệu
│   ├── features/     # Tính lợi suất, lọc thanh khoản, ma trận tương quan
│   ├── analysis/     # Phân cụm, so sánh với sàn, so sánh hai giai đoạn
│   └── visualization/# Biểu đồ: heatmap, dendrogram, mạng lưới
├── tests/            # Kiểm thử tự động
├── configs/          # Tham số (ngày giai đoạn, số mã, ngưỡng thanh khoản)
├── reports/          # Báo cáo, figures/
└── docs/             # Tài liệu phương pháp, từ điển dữ liệu
```

Quy tắc: luồng dữ liệu đi một chiều `raw → interim → processed → reports`. Không sửa tay file trong `raw/`.

## 4. Lộ trình

| Giai đoạn | Nội dung | Trạng thái |
|---|---|---|
| 0 | Khảo sát dữ liệu & dựng cấu trúc | ✅ Xong — chờ duyệt |
| 1 | Chuẩn bị môi trường Python; chốt nguồn dữ liệu | ⏳ Chờ duyệt |
| 2 | Thu thập/sao chép dữ liệu vào `data/raw` + bảng tham chiếu sàn | ⏳ |
| 3 | Kiểm tra chất lượng & làm sạch | ⏳ |
| 4 | Chọn ~300 mã thanh khoản cao; định nghĩa 2 giai đoạn | ⏳ |
| 5 | Tính lợi suất & ma trận tương quan 44.850 cặp | ⏳ |
| 6 | Phân cụm; so sánh với sàn (ARI/NMI); so sánh 2 giai đoạn | ⏳ |
| 7 | Kiểm định độ vững & viết báo cáo | ⏳ |

Chi tiết từng giai đoạn: xem mục 7 của báo cáo khảo sát.

## 5. Quy tắc an toàn dữ liệu

- Không lưu API key/token trong code hay notebook; nếu cần thì dùng file `.env` (đã nằm trong `.gitignore`).
- Không dùng dữ liệu của dự án khác (Foreign_Flow_Radar, Fin_Bot, …) khi chưa được chủ dự án đồng ý.
- Không tạo dữ liệu giả thay cho dữ liệu thực.
