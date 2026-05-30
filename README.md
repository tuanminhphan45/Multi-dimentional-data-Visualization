# Báo cáo trực quan hóa dữ liệu thời tiết và khí hậu

**Tên môn học:** Trực quan hóa Dữ liệu  
**Công cụ sử dụng:** Python 3.12, pandas, matplotlib, seaborn, numpy  
**Script chính:** `src/create_visualizations.py`  
**Output:** 4 file `.png` độ phân giải 300 DPI trong thư mục `output/`

## 1. Giới thiệu

Dự án này xây dựng bốn biểu đồ trực quan hóa dữ liệu nhằm khảo sát các mẫu hình thời tiết và khí hậu theo không gian, thời gian và nhiều biến định lượng. Ba bộ dữ liệu được sử dụng gồm dữ liệu thời tiết hằng ngày của 5 thành phố, dữ liệu dị thường nhiệt độ toàn cầu theo tháng và dữ liệu lượng mưa theo tháng tại các địa điểm nông nghiệp ở Minnesota.

Mục tiêu chính của bài tập là thực hành quy trình trực quan hóa dữ liệu: đọc dữ liệu, tiền xử lý, chuyển đổi cấu trúc bảng, lựa chọn biểu đồ phù hợp và rút ra nhận xét khoa học từ hình ảnh trực quan.

## 2. Cấu trúc thư mục

```text
.
├── data/
│   ├── weather_data.csv
│   ├── global_temp.csv
│   └── minnesota_weather.csv
├── output/
│   ├── weather_heatmap.png
│   ├── weather_scatter.png
│   ├── global_temp_heatmap.png
│   └── minnesota_precip_line.png
├── src/
│   └── create_visualizations.py
└── README.md
```

## 3. Mô tả các bộ dữ liệu

### 3.1. `weather_data.csv`

**Nguồn:** gói `mosaicData` trong R, bộ dữ liệu `Weather`.  
**Nội dung:** dữ liệu quan trắc thời tiết hằng ngày của 5 thành phố gồm Auckland, Beijing, Chicago, Mumbai và San Diego trong giai đoạn 2016–2017. Các biến chính được sử dụng gồm `city`, `month`, `avg_temp`, `avg_humidity` và `precip`.


### 3.2. `global_temp.csv`

**Nguồn:** NASA GISTEMP v4, file `GLB.Ts+dSST.csv`.  
**Nội dung:** dữ liệu dị thường nhiệt độ bề mặt đất liền–đại dương toàn cầu theo tháng từ năm 1880 đến 2025, tính theo °C so với mốc cơ sở 1951–1980.

### 3.3. `minnesota_weather.csv`

**Nguồn:** gói `agridat` trong R, bộ dữ liệu `minnesota.barley.weather`.  
**Nội dung:** dữ liệu tóm tắt thời tiết hằng tháng tại 6 địa điểm nông nghiệp ở Minnesota trong giai đoạn 1927–1936. Biến chính dùng trong bài là `site`, `year`, `mo` và `precip`.



## 4. Tiền xử lý dữ liệu

### 4.1. Tiền xử lý `weather_data.csv`

Cột `precip` có chứa ký hiệu `"T"` đại diện cho lượng mưa rất nhỏ, còn gọi là trace precipitation. Để phục vụ trực quan hóa, cột này được chuyển sang dạng số bằng `pd.to_numeric(errors='coerce')`, sau đó các giá trị không chuyển đổi được được thay bằng `0.0`.

Đối với biểu đồ heatmap nhiệt độ, dữ liệu được nhóm theo `city` và `month`, sau đó tính trung bình `avg_temp`. Bảng kết quả được pivot thành ma trận `city × month`, trong đó mỗi ô biểu diễn nhiệt độ trung bình của một thành phố tại một tháng.

### 4.2. Tiền xử lý `global_temp.csv`

File dữ liệu có dòng metadata ở đầu nên được đọc bằng `skiprows=1`. Giá trị thiếu được ký hiệu bằng `"***"` được thay bằng `pd.NA`. Sau đó, các cột tháng từ `Jan` đến `Dec` được chuyển sang kiểu số bằng `pd.to_numeric(errors='coerce')`.

Dữ liệu ban đầu ở dạng wide, mỗi năm là một dòng và mỗi tháng là một cột. Để trực quan hóa, chỉ giữ 12 cột tháng, chuyển sang dạng long với các trường `Year`, `Month`, `Anomaly`, ánh xạ tên tháng sang số tháng, rồi pivot lại thành ma trận `Year × MonthNum`. Chỉ số năm được sắp xếp tăng dần để biểu đồ phản ánh đúng trục thời gian lịch sử.

### 4.3. Tiền xử lý `minnesota_weather.csv`

Dữ liệu Minnesota có các cột năm `year` và tháng `mo`. Hai cột này được kết hợp để tạo cột `date = pd.to_datetime({year, month=mo, day=1})`, giúp vẽ line chart theo trục thời gian liên tục.

Bộ dữ liệu không có missing values đáng kể đối với mục tiêu trực quan hóa. Riêng khoảng trống của Duluth vào tháng 12/1931 được giữ nguyên, để biểu đồ thể hiện tự nhiên bằng đoạn ngắt trên đường biểu diễn thay vì nội suy giả tạo.

## 5. Mô tả các biểu đồ và nhận xét khoa học

### 5.1. Biểu đồ 1 — `weather_heatmap.png`

**Loại biểu đồ:** heatmap.  
**Lý do chọn:** heatmap phù hợp để biểu diễn ma trận hai chiều giữa thành phố và tháng, trong đó màu sắc giúp so sánh nhanh mức nhiệt trung bình giữa các nhóm.

**Các biến được mã hóa:**

- Trục X: tháng, từ 1 đến 12.
- Trục Y: thành phố.
- Màu sắc: nhiệt độ trung bình tháng, đơn vị °F.
- Nhãn trong ô: giá trị nhiệt độ trung bình làm tròn một chữ số thập phân.

**Nhận xét khoa học:** Mumbai là thành phố có nền nhiệt cao và ổn định nhất trong nhóm, với nhiệt độ trung bình năm khoảng 80.9°F trong dữ liệu. Tháng nóng nhất của Mumbai là tháng 5, đạt khoảng 86.6°F. Ngược lại, Beijing và Chicago thể hiện tính mùa vụ rất rõ: nhiệt độ thấp vào mùa đông và tăng mạnh vào các tháng mùa hè, phản ánh đặc trưng khí hậu lục địa mạnh hơn so với Auckland và San Diego.

### 5.2. Biểu đồ 2 — `weather_scatter.png`

**Loại biểu đồ:** scatter plot đa biến.  
**Lý do chọn:** scatter plot phù hợp để khảo sát quan hệ giữa hai biến định lượng là độ ẩm và nhiệt độ. Việc thêm màu theo thành phố và kích thước điểm theo lượng mưa giúp biểu diễn đồng thời nhiều chiều dữ liệu.

**Các biến được mã hóa:**

- Trục X: độ ẩm tương đối trung bình ngày, đơn vị %.
- Trục Y: nhiệt độ trung bình ngày, đơn vị °F.
- Màu sắc: thành phố.
- Kích thước điểm: lượng mưa trong ngày, đơn vị inches.
- Mỗi điểm: một quan trắc thời tiết hằng ngày.

**Nhận xét khoa học:** Quan hệ tuyến tính tổng thể giữa độ ẩm trung bình và nhiệt độ trung bình không mạnh; hệ số tương quan trong dữ liệu chỉ khoảng 0.14. Tuy nhiên, biểu đồ cho thấy các cụm khí hậu khác nhau giữa các thành phố. Mumbai tập trung ở vùng nhiệt độ cao và có nhiều điểm mưa lớn, phản ánh đặc điểm nóng ẩm và mưa theo mùa. Trong khi đó, Beijing và Chicago phân tán rộng hơn theo trục nhiệt độ, cho thấy biên độ nhiệt ngày giữa các mùa lớn hơn.

### 5.3. Biểu đồ 3 — `global_temp_heatmap.png`

**Loại biểu đồ:** heatmap chuỗi thời gian năm × tháng.  
**Lý do chọn:** heatmap phù hợp để biểu diễn dữ liệu khí hậu dài hạn vì nó cho phép quan sát đồng thời biến động theo năm và theo tháng. Dải màu xanh–đỏ giúp phân biệt nhanh các giai đoạn lạnh hơn hoặc nóng hơn so với mốc cơ sở 1951–1980.

**Các biến được mã hóa:**

- Trục X: tháng, từ Jan đến Dec.
- Trục Y: năm, từ 1880 đến 2025.
- Màu sắc: dị thường nhiệt độ, đơn vị °C, so với giai đoạn cơ sở 1951–1980.
- Thang màu: cố định từ -1.5°C đến 1.5°C để giữ khả năng so sánh giữa các năm.

**Nhận xét khoa học:** Biểu đồ cho thấy sự chuyển dịch rõ rệt từ các ô màu xanh nhạt/xám trong giai đoạn đầu chuỗi thời gian sang các ô màu đỏ đậm hơn sau thập niên 1980. Trong dữ liệu sử dụng, trung bình dị thường nhiệt độ trước năm 1980 khoảng -0.15°C, trong khi từ năm 1980 trở đi khoảng +0.58°C. Các năm gần đây như 2023–2025 có màu đỏ nổi bật, cho thấy dị thường nhiệt độ dương xuất hiện nhất quán ở hầu hết các tháng.

### 5.4. Biểu đồ 4 — `minnesota_precip_line.png`

**Loại biểu đồ:** line chart nhiều chuỗi.  
**Lý do chọn:** line chart phù hợp với dữ liệu lượng mưa theo tháng vì nó thể hiện được sự biến động liên tục theo thời gian. Việc tô màu theo `site` giúp so sánh đồng thời nhiều địa điểm.

**Các biến được mã hóa:**

- Trục X: thời gian theo tháng trong giai đoạn 1927–1936.
- Trục Y: lượng mưa tháng, đơn vị inches.
- Màu sắc: địa điểm quan trắc.
- Mỗi đường: chuỗi lượng mưa của một địa điểm.

**Nhận xét khoa học:** Lượng mưa tại các địa điểm Minnesota có tính mùa vụ rõ rệt. Trung bình theo tháng trong dữ liệu cho thấy lượng mưa thấp hơn vào mùa đông, đặc biệt tháng 1–2, và tăng mạnh vào cuối xuân đến mùa hè. Tháng 6 có lượng mưa trung bình cao nhất, khoảng 3.33 inches. Biểu đồ cũng cho thấy một số sự kiện mưa cực trị cục bộ, nổi bật là Waseca tháng 8/1935 với lượng mưa 10.11 inches.

## 6. Hạn chế và hướng phát triển

Một hạn chế của bài phân tích là dữ liệu thời tiết thành phố chỉ bao phủ giai đoạn 2016–2017, nên chưa đủ dài để kết luận xu hướng khí hậu dài hạn. Ngoài ra, dữ liệu đang giữ đơn vị gốc là °F và inches, có thể gây khó so sánh với các báo cáo khoa học thường dùng °C và mm. Việc quy đổi `"T"` thành `0.0` giúp xử lý dữ liệu thuận tiện, nhưng cũng làm mất thông tin về các lượng mưa rất nhỏ.

Với dữ liệu GISTEMP, năm 2025 trong file có thể là năm chưa hoàn tất đầy đủ 12 tháng, vì vậy các nhận xét về năm này cần hiểu là dựa trên phần dữ liệu hiện có. Với biểu đồ scatter, hiện tượng chồng điểm có thể làm khó quan sát mật độ ở vùng có nhiều quan trắc.

Hướng phát triển tiếp theo gồm: chuyển đổi toàn bộ đơn vị sang hệ SI, bổ sung kiểm định thống kê hoặc mô hình hồi quy để định lượng quan hệ giữa biến, xây dựng dashboard tương tác, thêm phân tích mùa vụ và chú thích các sự kiện cực trị nổi bật trên biểu đồ.


