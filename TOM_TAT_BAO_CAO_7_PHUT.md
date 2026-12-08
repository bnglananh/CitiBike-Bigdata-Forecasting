# TRỌNG TÂM KIẾN THỨC BÁO CÁO ĐỒ ÁN BIG DATA

**Đề tài:** Phân tích và Dự báo Nhu cầu Sử dụng Xe Công cộng (Citi Bike NYC)  
**GVHD:** ThS. Ngô Dương Hà | **Nhóm:** Bùi Ngọc Lan Anh – Nguyễn Đức Tâm

---

## 1. BÀI TOÁN & DỮ LIỆU

- **Mục tiêu bài toán:** Bài toán **Hồi quy chuỗi thời gian không gian** (*Spatio-Temporal Regression*).
  - **Đầu vào:** 16 đặc trưng số rút trích từ lịch sử chuyến đi.
  - **Đầu ra (Target):** Số lượt thuê xe khởi hành tại từng trạm trong mỗi khung 1 giờ (`trips`).
- **Bộ dữ liệu (Citi Bike NYC – năm 2024):**
  - **Thời gian:** 4 tháng đại diện 4 mùa: **T01 (Đông), T04 (Xuân), T07 (Hè), T10 (Thu)**.
  - **Quy mô:** **14.978.098** chuyến thô (**2,79 GB** CSV $\rightarrow$ **5,58 GB** trên HDFS với `replication = 2`, block 128 MB $\approx$ 46 block vật lý).
  - **Không gian:** Tập trung **Top 400 trạm bận nhất**, chiếm **46,91%** (7.026.653 chuyến) lưu lượng toàn hệ thống NYC.
  - **Mô hình xử lý:** **Batch Processing** (do dữ liệu công bố theo lô hàng tháng trên Amazon S3).

---

## 2. CÔNG NGHỆ, HẠ TẦNG & KIẾN TRÚC 5 TẦNG HDFS

- **Hạ tầng triển khai (Docker Compose – Windows 11, Core i5-11400H, 16 GB RAM, cấp 8 GB cho Docker/WSL2):**
  - **Lưu trữ phân tán:** Apache Hadoop **3.3.6** (1 NameNode + 2 DataNodes, `replication = 2`) – UI: `localhost:9870`.
  - **Tính toán phân tán:** Apache Spark **3.5.1** (1 Master + 2 Workers, mỗi Worker 2 cores / 3 GB RAM) – UI: `localhost:8080`.
  - **Ngôn ngữ & ML:** Python 3.11, PySpark 3.5.1 (Spark MLlib), Scikit-Learn 1.3+, Joblib, Pandas, PyArrow.
  - **Trực quan hóa:** Streamlit, Plotly, Folium – UI: `localhost:8501`.
- **Kiến trúc 5 tầng dữ liệu trên HDFS:**
  1. `/citibike/raw`: CSV gốc (`year=2024/month=MM`).
  2. `/citibike/cleaned`: Parquet sau làm sạch (phân vùng theo `month`).
  3. `/citibike/hourly`: Bảng tổng hợp `trạm × giờ` đã Zero-filling.
  4. `/citibike/features`: Tập 16 đặc trưng đã chia `train / val / test`.
  5. `/citibike/serving`: Parquet tổng hợp + `rf_serving_model.joblib` (Dashboard đọc cục bộ, không cần bật Spark khi mở web).

---

## 3. TIỀN XỬ LÝ, ZERO-FILLING & KỸ THUẬT ĐẶC TRƯNG

### 3.1. Làm sạch dữ liệu (`jobs/02_clean.py`) – 6 quy tắc lọc
- Loại: trùng `ride_id` (0), NULL thời gian (0), thời lượng $\le 0\text{s}$ hoặc $> 24\text{h}$ (3.245), chuyến ảo $< 60\text{s}$ cùng trạm (4.120), tọa độ ngoài NYC (118), thiếu `start_station_id` (162.450).
- **Kết quả:** Giữ lại **14.808.165** bản ghi hợp lệ (**98,87%**).

### 3.2. Lưới không gian – thời gian & Zero-filling (`jobs/03_hourly.py`)
- **Lý do bắt buộc:** Giờ trạm vắng khách không có dòng dữ liệu $\rightarrow$ không điền `0` sẽ khiến mô hình học lệch và dự báo vống lên.
- **Cách làm:** Top 400 trạm `crossJoin` với trục giờ liên tục `explode(sequence(...))` từ giờ hoạt động đầu tiên của mỗi trạm $\rightarrow$ `left join` + `fillna(0)`.
- **Kết quả:** **1.152.000 dòng** (bỏ 28.800 giờ trước khi trạm hoạt động), trong đó **31,4%** số giờ có nhu cầu bằng 0 (*zero-demand*).

### 3.3. Quy luật nhu cầu chính (EDA)
- **Ngày thường:** 2 đỉnh rõ rệt lúc **8h** (8,612 chuyến/trạm-giờ) và **17h–18h** (đỉnh **9,656**).
- **Cuối tuần:** 1 đỉnh giữa ngày **13h–15h** (5,50–5,79), thấp nhất khung **2h–5h sáng**.
- **Theo thứ & trạm:** Thứ Năm cao nhất (4,597), Chủ Nhật thấp nhất (2,185); trạm đông nhất: **W 21 St & 6 Ave**.

### 3.4. Bộ 16 đặc trưng chuẩn & Chống rò rỉ (`jobs/04_features.py`)
| Nhóm | Số lượng | Tên đặc trưng & Ý nghĩa |
| :--- | :---: | :--- |
| **Lịch** | 5 | `hour`, `dow`, `month`, `is_weekend` (T7/CN), `is_peak` (7–9h, 17–19h ngày thường) |
| **Chu kỳ** | 4 | `hour_sin`, `hour_cos` ($P=24$); `dow_sin`, `dow_cos` ($P=7$) — giữ tính vòng tròn (23h gần 0h) |
| **Trễ & trượt** | 4 | `lag_1`, `lag_24`, `lag_168`, `roll_mean_3` — tính qua `Window.partitionBy(station_id, year, month)` |
| **Không gian & trạm** | 3 | `lat`, `lng`, `station_mean` (chỉ tính trên Train rồi join sang Val/Test; trạm mới gán `0.0`) |

- **Chia tập chống Data Leakage (912.000 dòng sau khi bỏ 7 ngày đầu warm-up mỗi tháng cho `lag_168`):**
  - **Train (ngày 8–20):** 499.200 dòng (**54,7%**)
  - **Validation (ngày 21–25):** 192.000 dòng (**21,1%**)
  - **Test (ngày 26–cuối tháng):** 220.800 dòng (**24,2%**)

---

## 4. MÔ HÌNH HỒI QUY, ĐỘ ĐO & KẾT QUẢ

### 4.1. Độ đo đánh giá
- **MAE:** Sai số tuyệt đối trung bình (cùng đơn vị số chuyến).
- **RMSE:** Phạt nặng sai số lớn (giờ cao điểm) $\rightarrow$ **tiêu chí chính chọn mô hình trên Validation**.
- **$R^2$:** Tỷ lệ phương sai dữ liệu mô hình giải thích được.
- **WMAPE** ($\frac{\sum|y-\hat{y}|}{\sum|y|}$): Thay cho MAPE vì có 31,4% giờ $y = 0$ (tránh chia cho 0).

### 4.2. So sánh 8 mô hình (2 Baseline + 6 Spark MLlib – `jobs/05`, `jobs/06`)

| Hạng | Mô hình | MAE Val | RMSE Val | $R^2$ Val | WMAPE Val | RMSE Test | $R^2$ Test | Fit (s) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **#1** | **Random Forest** (40 cây, depth 10) | **1,761** | **2,733** | **0,6495** | **44,71%** | **2,748** | **0,6472** | 9,8 |
| #2 | GBT Regressor | 1,780 | 2,758 | 0,6431 | 45,17% | 2,772 | 0,6410 | 15,4 |
| #3 | Decision Tree | 1,847 | 2,904 | 0,6045 | 46,88% | 2,918 | 0,6021 | 1,6 |
| #4 | Lasso Regression (L1) | 1,847 | 2,909 | 0,6029 | 46,89% | 2,925 | 0,6004 | 0,9 |
| #5 | Ridge Regression (L2) | 1,856 | 2,913 | 0,6018 | 47,11% | 2,929 | 0,5998 | 1,4 |
| #6 | Linear Regression (OLS) | 1,856 | 2,913 | 0,6018 | 47,12% | 2,929 | 0,5998 | 5,8 |
| Ref | Historical Mean | 2,109 | 3,350 | 0,4734 | 53,53% | 3,362 | 0,4710 | 0,0 |
| Ref | Seasonal Naive (`lag_168`) | 2,391 | 3,791 | 0,3256 | 60,69% | 3,805 | 0,3228 | 0,0 |

- **Kết luận mô hình:** Random Forest tốt nhất — giảm RMSE **27,9%** so với Seasonal Naive, **18,4%** so với Historical Mean và **6,2%** so với Linear Regression.
- **Model Serving (`jobs/export_serving_model.py`):** Đóng gói Random Forest scikit-learn (`rf_serving_model.joblib`, 16 đặc trưng, suy luận $< 15\text{ ms}$). Metric artifact: MAE **2,567**, RMSE **3,966**, $R^2$ **0,7821**.
- **Phân tích sai số (`test_sample.parquet` 5.000 dòng – MAE 2,548 / RMSE 3,940):** Sai số tập trung ở giờ cao điểm (MAE **4,596** lúc 17–18h so với **0,751** lúc 2–5h) và nhóm nhu cầu $> 10$ chuyến/giờ (MAE **4,603**).

---

## 5. THỰC NGHIỆM BIG DATA (`jobs/08_bigdata_experiments.py`)

- **Parquet vs CSV (~15 triệu dòng, đếm lượt theo `start_station_id`, trung vị 3 lần chạy):**
  - Dung lượng: **2,79 GB $\rightarrow$ 0,98 GB** (**giảm 64,8%**).
  - Tốc độ truy vấn: **28,45s $\rightarrow$ 3,78s** (**nhanh gấp 7,52×**) nhờ **Column Pruning + Snappy**.
- **Hadoop Streaming vs Spark DataFrame:** Hadoop Streaming (Local Runner): **184,6s** vs Spark In-Memory: **24,2s** *(lưu ý: khác môi trường tài nguyên nên chỉ mang tính minh họa thực nghiệm, không khẳng định speedup phân tán tuyệt đối 7,6×)*.

---

## 6. DASHBOARD STREAMLIT (`dashboard/app.py`) – 5 TAB

1. **Tab 1 – Xu hướng thời gian:** Biểu đồ theo giờ, thứ, tháng và Heatmap `Giờ × Thứ`.
2. **Tab 2 – Bản đồ GIS (Folium):** Mạng lưới trạm đổi màu & bán kính động theo khung giờ.
3. **Tab 3 – Điểm nóng:** Top 20 trạm bận nhất NYC.
4. **Tab 4 – Đấu trường mô hình:** Bảng xếp hạng & trực quan hóa 8 mô hình.
5. **Tab 5 – Smart Dispatch Cockpit (`rf_serving_model.joblib`, < 15ms) gồm 2 chế độ:**
   - **Kiểm thử Tập Test:** Đối chiếu 3 chiều (*Lag 1 – Dự báo $\hat{y}$ – Thực tế $y$*) & sai số $\Delta$.
   - **Dự báo Tương lai:** Chọn trạm, ngày/giờ bất kỳ & quán tính `lag_1` $\rightarrow$ tự tính 16 đặc trưng, dự báo nhu cầu và xuất **Phiếu gợi ý điều phối** (`FUTURE-DISPATCH` $\ge 18$ xe, `FUTURE-CAPACITY` $\le 3$ xe, `FUTURE-BALANCED` cân bằng).

---

## 7. HẠN CHẾ & HƯỚNG PHÁT TRIỂN

- **Hạn chế:**
  1. Cụm Docker giả lập trên 1 máy đơn; dữ liệu 4 tháng, Top 400 trạm.
  2. Xử lý theo lô (chưa streaming); mới dự báo **lượt đi** (chưa tính lượt đến/tồn kho thực tế $\rightarrow$ phiếu điều phối chỉ mang tính mô phỏng).
  3. Chưa có biến ngoại sinh (thời tiết, sự kiện); `station_mean` rò rỉ nhẹ nội bộ trong Train (an toàn trên Val/Test).
  4. Chia ngày trong tháng khiến Test T01 đứng trước Train các tháng sau trên trục thời gian tổng thể.
- **Hướng phát triển:** (1) Kafka + Spark Structured Streaming; (2) API thời tiết NOAA & lịch sự kiện; (3) Deep Learning (LSTM, TFT, GNN); (4) Kiểm định Forward-chaining & cụm đa nút thực tế.

---

## 8. CÂU HỎI PHẢN BIỆN TRỌNG TÂM & TRẢ LỜI NHANH

1. **Vì sao phải Zero-filling?** Không điền `0` cho giờ vắng khách (31,4% lưới) thì mô hình chỉ học giờ có khách $\rightarrow$ dự báo bị vống cao.
2. **Vì sao dùng WMAPE thay MAPE?** Có 31,4% giờ thực tế bằng `0`, MAPE bị lỗi chia cho 0.
3. **Vì sao mã hóa Sin/Cos cho giờ/thứ?** Để giữ tính tuần hoàn vòng tròn (23h sát 0h thay vì cách nhau 23 đơn vị).
4. **Vì sao RMSE Spark (2,748) khác RMSE Tab 5 (3,966)?** Tab 5 dùng artifact scikit-learn riêng để suy luận web $< 15\text{ms}$ không cần Spark; khác thư viện & tập mẫu nên không so sánh gộp chung.
5. **Chống Data Leakage bằng cách nào?** Chia theo ngày (không shuffle); Window phân vùng theo `(station_id, year, month)` + bỏ 7 ngày warm-up; đóng băng `station_mean` từ Train sang Val/Test.
6. **Dữ liệu 2024 sao Tab 5 dự báo được tương lai?** Chế độ 1 kiểm chứng trên tập Test 2024; Chế độ 2 nhận ngày/giờ bất kỳ + quán tính `lag_1`, tự trích xuất 16 đặc trưng chuẩn để suy luận kịch bản vận hành tương lai.
