# Quy Trình Thực Hiện Đề Tài (Từ Dữ Liệu Thô Đến Web Dashboard)

**Đề tài:** Phân tích và Dự báo Nhu cầu Sử dụng Xe Công cộng (Citi Bike NYC)  
**Hạ tầng:** Docker Compose (Hadoop HDFS 3.3.6 + Apache Spark 3.5.1) + Python / PySpark / Scikit-Learn / Streamlit

---

## Sơ Đồ Tổng Quan Pipeline (6 Bước – 5 Tầng HDFS)

```text
[CSV Thô (4 mùa 2024)]
        │
        ▼  Bước 1: Đưa lên HDFS (/citibike/raw)
[14.978.098 dòng | 2,79 GB CSV | 5,58 GB HDFS (×2)]
        │
        ▼  Bước 2: Làm sạch (jobs/02_clean.py → /citibike/cleaned)
[14.808.165 dòng hợp lệ (98,87%) | Parquet Snappy]
        │
        ▼  Bước 3: Lưới Trạm × Giờ & Zero-filling (jobs/03_hourly.py → /citibike/hourly)
[Top 400 trạm | 1.152.000 dòng | 31,4% giờ bằng 0]
        │
        ▼  Bước 4: Trích xuất 16 đặc trưng & Chia tập (jobs/04_features.py → /citibike/features)
[912.000 dòng | Train (54,7%) - Val (21,1%) - Test (24,2%)]
        │
        ▼  Bước 5: Huấn luyện, Đánh giá & Đóng gói Model (jobs/05, 06, export_serving_model.py)
[So sánh 8 mô hình → Chọn Random Forest (#1) → Xuất rf_serving_model.joblib]
        │
        ▼  Bước 6: Xuất dữ liệu Serving & Web Dashboard (jobs/07_export_serving.py → dashboard/app.py)
[Web Streamlit 5 Tab tại localhost:8501 (< 15 ms, không cần bật Spark)]
```

---

## Chi Tiết Từng Bước Trong Quy Trình

### Bước 1: Thu thập dữ liệu & Đưa lên HDFS (`/citibike/raw`)
- **Đầu vào:** File CSV thô tải từ Citi Bike System Data gồm **4 tháng năm 2024** đại diện 4 mùa: T01 (Đông), T04 (Xuân), T07 (Hè), T10 (Thu).
- **Xử lý:**
  - Khởi chạy cụm Docker (`docker/docker-compose.yml`) gồm 1 NameNode + 2 DataNodes (Hadoop 3.3.6) và 1 Master + 2 Workers (Spark 3.5.1).
  - Đẩy dữ liệu CSV lên HDFS phân vùng theo năm/tháng (`year=2024/month=MM`) với cấu hình `block size = 128 MB` và hệ số nhân bản `replication = 2`.
- **Đầu ra:** **14.978.098 dòng** (**2,79 GB** CSV gốc $\rightarrow$ **5,58 GB** vật lý trên HDFS). Chạy `jobs/01_explore.py` để kiểm tra schema, đếm dòng và phát hiện dữ liệu lỗi.

---

### Bước 2: Làm sạch dữ liệu & Chuyển sang Parquet (`/citibike/cleaned`)
- **File xử lý:** `jobs/02_clean.py`
- **Xử lý:** Đọc CSV từ `/raw` bằng PySpark, áp dụng **6 quy tắc lọc** trong một lượt quét:
  1. Loại bản ghi trùng `ride_id` (0 dòng).
  2. Loại bản ghi có thời điểm bắt đầu/kết thúc bị `NULL` (0 dòng).
  3. Loại chuyến có thời lượng $\le 0\text{ giây}$ hoặc $> 24\text{ giờ}$ (3.245 dòng).
  4. Loại chuyến đi ảo ($< 60\text{ giây}$ và cùng trạm đi/đến: 4.120 dòng).
  5. Loại tọa độ GPS nằm ngoài khung thành phố New York (118 dòng).
  6. Loại bản ghi thiếu `start_station_id` (162.450 dòng).
- **Đầu ra:** Giữ lại **14.808.165 bản ghi hợp lệ (98,87%)**, ghi ra định dạng **Parquet** (nén Snappy, phân vùng theo `month`) tại `/citibike/cleaned`.

---

### Bước 3: Tổng hợp lưới Trạm × Giờ & Zero-filling (`/citibike/hourly`)
- **File xử lý:** `jobs/03_hourly.py`
- **Xử lý:**
  1. Cắt thời gian về khung giờ (`date_trunc('hour', started_at)`) và đếm số lượt thuê (`trips`) theo từng `(station_id, hour_ts)`.
  2. Lọc **Top 400 trạm** có tổng lượt thuê cao nhất (chiếm 46,91% lưu lượng toàn hệ thống).
  3. Dùng `explode(sequence(min_ts, max_ts, 1 hour))` sinh trục thời gian liên tục theo từng tháng, `crossJoin` với 400 trạm (tính từ giờ có chuyến đầu tiên của trạm đó).
  4. `left join` bảng đếm chuyến vào lưới và dùng `fillna(0)` (**Zero-filling**) để điền `0` cho mọi giờ trạm không có khách.
- **Đầu ra:** Lưới đều đặn **1.152.000 dòng** (trong đó **31,4%** số giờ có `trips = 0`), lưu Parquet tại `/citibike/hourly`.

---

### Bước 4: Tạo 16 đặc trưng & Chia tập Train/Val/Test (`/citibike/features`)
- **File xử lý:** `jobs/04_features.py`
- **Xử lý:**
  1. **Trích xuất 16 đặc trưng số:**
     - *5 biến lịch:* `hour`, `dow`, `month`, `is_weekend`, `is_peak` (7–9h, 17–19h ngày thường).
     - *4 biến chu kỳ lượng giác:* `hour_sin`, `hour_cos`, `dow_sin`, `dow_cos`.
     - *4 biến trễ & trượt:* `lag_1` (1h trước), `lag_24` (24h trước), `lag_168` (1 tuần trước), `roll_mean_3` (TB 3h gần nhất) bằng `Window.partitionBy('station_id', 'year', 'month')`.
     - *3 biến không gian/trạm:* `lat`, `lng`, `station_mean`.
  2. **Chống rò rỉ dữ liệu (Data Leakage):**
     - Loại bỏ **7 ngày đầu mỗi tháng** (~240.000 dòng *warm-up* để đủ lịch sử tính `lag_168`).
     - Chia theo thứ tự ngày trong từng tháng: **Train (ngày 8–20)**, **Validation (ngày 21–25)**, **Test (ngày 26–cuối tháng)**.
     - Tính `station_mean` **chỉ trên tập Train** rồi `join` sang Validation và Test (trạm chưa thấy gán `0.0`).
- **Đầu ra:** **912.000 dòng** sạch chia 3 thư mục `/train` (499.200 dòng – 54,7%), `/val` (192.000 dòng – 21,1%) và `/test` (220.800 dòng – 24,2%).

---

### Bước 5: Huấn luyện, Đánh giá & Đóng gói mô hình Serving
- **File xử lý:** `jobs/05_baseline.py`, `jobs/06_train_eval.py`, `jobs/export_serving_model.py`
- **Xử lý:**
  1. Chạy **2 Baseline** (`Historical Mean`, `Seasonal Naive`) và **6 thuật toán Spark MLlib** (`Linear Regression`, `Ridge`, `Lasso`, `Decision Tree`, `Random Forest`, `GBT`).
  2. Dùng `VectorAssembler` gom 16 đặc trưng, đánh giá trên tập Validation (chọn mô hình theo **RMSE**) và kiểm chứng lại trên Test bằng 4 độ đo: **MAE, RMSE, $R^2$, WMAPE**.
  3. **Random Forest** (40 cây, `maxDepth=10`) đạt hạng #1 (RMSE Val = **2,733**, RMSE Test = **2,748**, $R^2$ = **0,6472**).
  4. Do mô hình Spark MLlib cần cụm Spark để chạy suy luận, `jobs/export_serving_model.py` huấn luyện lại **Random Forest scikit-learn** trên đúng 16 đặc trưng đó (đồng bộ `is_weekend = dow in [6, 7]`) và lưu thành file nhị phân `rf_serving_model.joblib` kèm `test_sample.parquet` (5.000 mẫu Test).

---

### Bước 6: Xuất dữ liệu Serving & Hiển thị Web Dashboard (`/citibike/serving`)
- **File xử lý:** `jobs/07_export_serving.py` $\rightarrow$ `dashboard/app.py`
- **Xử lý:**
  1. Tổng hợp sẵn các bảng thống kê nhỏ gọn (`by_hour.parquet`, `by_dow.parquet`, `by_month.parquet`, `heat.parquet`, `by_station.parquet`, `station_hour_avg.parquet`, `metrics.parquet`) từ HDFS ra thư mục cục bộ `dashboard/data/`.
  2. Khởi chạy Web **Streamlit** (`streamlit run dashboard/app.py`). Nhờ đọc trực tiếp Parquet cục bộ và `rf_serving_model.joblib`, Dashboard chạy độc lập, phản hồi tức thì ($< 15\text{ ms}$) mà không cần bật Spark/HDFS.
- **Đầu ra (Giao diện Web 5 Tab tại `localhost:8501`):**
  - **Tab 1:** Xu hướng thời gian (giờ, thứ, tháng, Heatmap).
  - **Tab 2:** Bản đồ điều phối trực quan Folium (màu sắc & bán kính trạm thay đổi theo khung giờ).
  - **Tab 3:** Top 20 trạm điểm nóng.
  - **Tab 4:** Bảng xếp hạng & biểu đồ đối chiếu 8 mô hình.
  - **Tab 5:** Suy luận trực tiếp với 2 chế độ: **Kiểm thử tập Test** (đối chiếu Dự báo vs Thực tế) và **Dự báo Tương lai** (chọn ngày/giờ/trạm + `lag_1` $\rightarrow$ tự sinh Phiếu gợi ý điều phối xe).
