# Kịch Bản Báo Cáo Đồ Án Big Data (~7 Phút, Kèm Demo)

**Đề tài:** Phân tích và Dự báo Nhu cầu Sử dụng Xe Công cộng (Citi Bike NYC)  
**GVHD:** ThS. Ngô Dương Hà | **Phân công:** **Sinh viên 1** (Chương 1–2) & **Sinh viên 2** (Chương 3–4 + Demo)

---

## PHẦN 1: SINH VIÊN 1 — ĐẶT VẤN ĐỀ, DỮ LIỆU & NỀN TẢNG CÔNG NGHỆ

> "Kính thưa Quý thầy/cô. Nhóm chúng em xin báo cáo đồ án Big Data với đề tài **Phân tích và Dự báo Nhu cầu Sử dụng Xe Công cộng** trên bộ dữ liệu Citi Bike tại thành phố New York. Em xin trình bày phần Đặt vấn đề, Dữ liệu và Nền tảng công nghệ; phần Xây dựng hệ thống, Kết quả mô hình và Demo sẽ do bạn còn lại đảm nhiệm.

> **Về bài toán:** Tại New York, nhu cầu thuê xe đạp công cộng biến động mạnh theo khung giờ, thứ trong tuần, mùa và khu vực, dẫn đến tình trạng trạm thiếu xe giờ cao điểm trong khi trạm khác lại tồn đọng xe. Nhóm giải quyết bài toán này dưới dạng **Hồi quy chuỗi thời gian không gian (Spatio-Temporal Regression)**: từ dữ liệu lịch sử chuyến đi, trích xuất vector đặc trưng để dự báo **số lượt xe khởi hành tại từng trạm trong mỗi khung 1 giờ**.

> **Về bộ dữ liệu:** Nhóm sử dụng dữ liệu mở Citi Bike năm 2024 qua **4 tháng đại diện 4 mùa (T01, T04, T07, T10)**, tổng cộng **14.978.098 chuyến đi thô**, dung lượng **2,79 GB CSV** (**5,58 GB** trên HDFS khi nhân bản $\times 2$). Phạm vi mô hình hóa tập trung vào **Top 400 trạm bận rộn nhất**, chiếm **46,91%** tổng lưu lượng toàn hệ thống NYC.

> **Về công nghệ & kiến trúc:** Do dữ liệu công bố theo lô hàng tháng, nhóm chọn kiến trúc **Batch Processing** trên cụm **Docker Compose** gồm **Apache Hadoop HDFS 3.3.6** (1 NameNode, 2 DataNodes, kích thước block 128 MB, nhân bản $\times 2$) để lưu trữ phân tán và **Apache Spark 3.5.1** (1 Master, 2 Workers) để xử lý *in-memory* và huấn luyện học máy qua **Spark MLlib**.  
> Dữ liệu nguồn giữ ở định dạng **CSV** tại tầng `/raw`, còn toàn bộ các tầng sau xử lý đều chuyển sang **Parquet** (dạng cột, nén Snappy, hỗ trợ *Column Pruning* chỉ đọc cột cần thiết). So với MapReduce phải ghi/đọc đĩa trung gian giữa các bước, Spark xử lý trên RAM với cơ chế *Lazy Evaluation*, *Window Function* để tạo biến trễ và `explode(sequence)` để sinh lưới thời gian.

> **Về kỹ thuật đặc trưng & đánh giá:** Để mô hình học đúng quy luật chuỗi thời gian và chống rò rỉ dữ liệu, nhóm sử dụng biến trễ quá khứ (`lag_1`, `lag_24`, `lag_168`, `roll_mean_3`), mã hóa chu kỳ **Sin/Cos** cho giờ ($P=24$) và thứ ($P=7$) nhằm giữ tính liên tục vòng tròn, đồng thời chia tập Train/Validation/Test theo thứ tự ngày. Nhóm đối chiếu **8 mô hình** (2 Baseline + 6 thuật toán Spark MLlib) qua **MAE, RMSE, $R^2$** và **WMAPE** (thay MAPE để tránh chia cho 0 tại các giờ không có chuyến), lấy **RMSE trên Validation** làm tiêu chí chọn mô hình tốt nhất.
>
> Sau đây em xin nhường lời cho bạn tiếp theo trình bày phần triển khai, kết quả thực nghiệm và Demo hệ thống."

---

## PHẦN 2: SINH VIÊN 2 — PIPELINE XỬ LÝ, KẾT QUẢ MÔ HÌNH, DEMO & KẾT LUẬN

> "Kính thưa Quý thầy/cô, tiếp nối phần trình bày vừa rồi, em xin trình bày quy trình xử lý dữ liệu, kết quả mô hình và Demo trực tiếp sản phẩm.

> **Về kiến trúc 5 tầng & Tiền xử lý dữ liệu:** Toàn bộ dữ liệu đi qua 5 tầng trên HDFS: `/raw` $\rightarrow$ `/cleaned` $\rightarrow$ `/hourly` $\rightarrow$ `/features` $\rightarrow$ `/serving`.  
> Ở bước làm sạch, nhóm áp dụng **6 quy tắc lọc** (loại trùng `ride_id`, NULL thời gian, thời lượng $\le 0\text{s}$ hoặc $> 24\text{h}$, chuyến ảo $< 60\text{s}$ cùng trạm, tọa độ ngoài NYC và thiếu mã trạm xuất phát), giữ lại **14.808.165 bản ghi sạch (98,87%)**.  
> Tiếp theo, nhóm thực hiện **Zero-filling**: `crossJoin` Top 400 trạm với trục giờ liên tục từ lúc trạm hoạt động và điền `0` cho các giờ vắng khách, thu được lưới **1.152.000 dòng** (trong đó **31,4%** số giờ bằng 0). Nhờ vậy mô hình không bị thiên lệch dự báo quá cao.

> **Về 16 đặc trưng & chống Data Leakage:** Nhóm trích xuất **16 đặc trưng số** chia 4 nhóm: 5 biến lịch (`hour`, `dow`, `month`, `is_weekend`, `is_peak`), 4 biến chu kỳ (`hour_sin/cos`, `dow_sin/cos`), 4 biến trễ/trượt (`lag_1`, `lag_24`, `lag_168`, `roll_mean_3` tính độc lập theo từng tháng) và 3 biến trạm (`lat`, `lng`, `station_mean`). Sau khi bỏ 7 ngày đầu mỗi tháng để khởi động cho `lag_168`, tập dữ liệu còn **912.000 dòng**, chia theo ngày trong từng tháng: **Train (ngày 8–20: 54,7%)**, **Validation (ngày 21–25: 21,1%)** và **Test (ngày 26–cuối tháng: 24,2%)**; trong đó `station_mean` được đóng băng từ Train sang Validation và Test.

> **Về kết quả mô hình & Thực nghiệm Big Data:**  
> - Trong **8 mô hình**, **Random Forest** (40 cây, `maxDepth=10`) đạt hiệu năng tốt nhất với **RMSE Validation 2,733**, **RMSE Test 2,748** và **$R^2$ Test 0,6472**, vượt qua GBT (2,772), Decision Tree (2,918), nhóm tuyến tính Linear/Ridge/Lasso (~2,929) và giảm **27,9%** RMSE so với Seasonal Naive. Phân tích sai số trên mẫu 5.000 dòng cho thấy sai số tập trung vào giờ cao điểm 17–18h (MAE 4,596) so với ban đêm 2–5h (MAE 0,751).  
> - Ở thực nghiệm lưu trữ trên tập ~15 triệu dòng, **Parquet giúp giảm 64,8% dung lượng đĩa** (2,79 GB xuống 0,98 GB) và **tăng tốc truy vấn nhanh gấp 7,52 lần** so với CSV. Nhóm cũng đối chiếu thử nghiệm Hadoop Streaming (184,6s ở Local Runner) và Spark DataFrame (24,2s trên RAM) để thấy ưu thế xử lý *in-memory*.

> **Phần Demo Dashboard trực tiếp (`localhost:8501`):**  
> *(Sinh viên 2 mở trình duyệt Dashboard Streamlit đọc Parquet cục bộ từ tầng `/serving`, thao tác nhanh qua các Tab)*  
> "Đây là ứng dụng **Dashboard Streamlit** gồm 5 Tab:  
> - **Tab 1 & Tab 3:** Trực quan hóa quy luật nhu cầu theo thời gian — ngày thường có 2 đỉnh cao điểm **8h** và **17h–18h**, cuối tuần đạt đỉnh giữa ngày **13h–15h** — cùng bảng xếp hạng Top 20 điểm nóng (đứng đầu là trạm `W 21 St & 6 Ave`).  
> - **Tab 2:** Bản đồ điều phối GIS bằng **Folium**, cho phép kéo thanh trượt khung giờ để quan sát màu sắc và mật độ trạm thay đổi theo không gian NYC.  
> - **Tab 4:** Đấu trường so sánh hiệu năng 8 mô hình theo các độ đo MAE, RMSE, $R^2$, WMAPE và thời gian huấn luyện.  
> - **Tab 5 (Smart Dispatch Cockpit):** Nạp mô hình Random Forest đóng gói sẵn (`rf_serving_model.joblib`, suy luận dưới 15ms) với **2 chế độ**:  
>   1. *Kiểm thử trên Tập Test:* Chọn trạm và mốc thời gian thực tế trong `test_sample.parquet` để đối chiếu trực tiếp giữa giá trị 1 giờ trước, dự báo của mô hình và thực tế ghi nhận.  
>   2. *Dự báo Vận hành Tương lai:* Chọn trạm bất kỳ, ngày/giờ tương lai và nhập quán tính 1 giờ trước (`lag_1`). Hệ thống tự tính 16 đặc trưng, dự báo lượt thuê và xuất **Phiếu gợi ý điều phối xe** (ví dụ cảnh báo cần cấp thêm xe khi vượt ngưỡng 18 xe/giờ)."

> **Kết luận, Hạn chế & Hướng phát triển:**  
> "Tổng kết lại, nhóm đã hoàn thành trọn vẹn pipeline Big Data từ lưu trữ HDFS, tiền xử lý Spark, huấn luyện mô hình MLlib đến Dashboard hỗ trợ điều phối. Nhóm cũng thẳng thắn nhìn nhận các hạn chế hiện tại như: cụm mới chạy giả lập trên một máy đơn; xử lý batch chưa theo thời gian thực; mới dự báo lượt xe đi mà chưa tính dòng ròng hay tồn kho vật lý tại trạm; và chưa có biến thời tiết. Trong tương lai, nhóm hướng tới tích hợp **Kafka + Spark Structured Streaming**, bổ sung **API thời tiết NOAA**, thử nghiệm **Deep Learning (LSTM, TFT, GNN)** và kiểm định **Forward-chaining** trên cụm đa nút.  
>
> Phần trình bày của nhóm đến đây là hết. Em xin cảm ơn Quý thầy/cô đã lắng nghe và rất mong nhận được góp ý từ Hội đồng ạ!"
