# Báo cáo trực quan hóa dữ liệu thời tiết và khí hậu

**Tên môn học:** Trực quan hóa Dữ liệu  
**Công cụ sử dụng:** Python 3.12, pandas, matplotlib, seaborn, numpy  
**Script chính:** `src/create_visualizations.py`  
**Output:** 4 file `.png` độ phân giải 300 DPI trong thư mục `output/`

## 1. Giới thiệu

Báo cáo này trình bày quy trình tiền xử lý và trực quan hóa ba bộ dữ liệu thời tiết/khí hậu được cung cấp trong bài tập. Mục tiêu là sử dụng các biểu đồ phù hợp để mô tả đặc điểm nhiệt độ, độ ẩm, lượng mưa và dị thường nhiệt độ theo không gian và thời gian.

Các biểu đồ được xây dựng bằng Python, trong đó `pandas` được dùng để đọc, làm sạch và biến đổi dữ liệu; `matplotlib` và `seaborn` được dùng để tạo heatmap, scatter plot và line chart. Phần nhận xét tập trung vào các mẫu hình có thể quan sát được từ biểu đồ, tránh suy diễn vượt quá phạm vi dữ liệu.

---

## 2. Mô tả các bộ dữ liệu

### 2.1. `weather_data.csv`

**Nguồn:** gói `mosaicData` trong R, bộ dữ liệu `Weather`.

**Nội dung dữ liệu:** bộ dữ liệu gồm các quan trắc thời tiết hằng ngày của 5 thành phố: Auckland, Beijing, Chicago, Mumbai và San Diego trong giai đoạn 2016–2017. Mỗi dòng tương ứng với một ngày quan trắc tại một thành phố.

**Các biến chính được sử dụng:**

- `city`: tên thành phố.
- `month`: tháng quan trắc, từ 1 đến 12.
- `avg_temp`: nhiệt độ trung bình ngày, đơn vị °F.
- `avg_humidity`: độ ẩm tương đối trung bình ngày, đơn vị %.
- `precip`: lượng mưa trong ngày, đơn vị inches; một số giá trị có ký hiệu `"T"` để biểu thị lượng mưa rất nhỏ.

Bộ dữ liệu này được dùng cho hai biểu đồ: heatmap nhiệt độ trung bình theo thành phố–tháng và scatter plot mô tả quan hệ giữa nhiệt độ, độ ẩm và lượng mưa.

### 2.2. `global_temp.csv`

**Nguồn:** NASA GISTEMP v4, file `GLB.Ts+dSST.csv`.

**Nội dung dữ liệu:** bộ dữ liệu chứa dị thường nhiệt độ bề mặt đất liền–đại dương toàn cầu theo tháng, từ năm 1880 đến 2025. Giá trị dị thường được tính theo °C so với giai đoạn cơ sở 1951–1980.

**Các biến chính được sử dụng:**

- `Year`: năm quan trắc.
- `Jan` đến `Dec`: dị thường nhiệt độ của từng tháng.
- Các cột tổng hợp mùa hoặc năm như `J-D`, `DJF`, `MAM`, `JJA`, `SON` có trong file gốc nhưng không được dùng để vẽ heatmap chính.

Bộ dữ liệu này được dùng để tạo heatmap năm × tháng, giúp quan sát sự thay đổi dị thường nhiệt độ toàn cầu trong chuỗi thời gian dài.

### 2.3. `minnesota_weather.csv`

**Nguồn:** gói `agridat` trong R, bộ dữ liệu `minnesota.barley.weather`.

**Nội dung dữ liệu:** bộ dữ liệu là tóm tắt thời tiết hằng tháng tại 6 địa điểm nông nghiệp ở Minnesota: Morris, StPaul, Crookston, GrandRapids, Waseca và Duluth trong giai đoạn 1927–1936.

**Các biến chính được sử dụng:**

- `site`: địa điểm quan trắc.
- `year`: năm quan trắc.
- `mo`: tháng quan trắc, từ 1 đến 12.
- `precip`: lượng mưa tháng, đơn vị inches.

Bộ dữ liệu này được dùng để vẽ line chart lượng mưa theo thời gian, trong đó mỗi đường biểu diễn một địa điểm.

---

## 3. Mô tả tiền xử lý dữ liệu

### 3.1. Tiền xử lý `weather_data.csv`

Bộ dữ liệu thời tiết hằng ngày có cột `precip` chứa cả giá trị số và ký hiệu `"T"`. Ký hiệu này biểu thị trace precipitation, tức là có mưa nhưng lượng mưa quá nhỏ để ghi nhận bằng một giá trị đo thông thường. Vì scatter plot cần dùng `precip` làm kích thước điểm nên cột này phải được chuyển sang dạng số.

Quy trình xử lý được thực hiện như sau:

```python
df["precip"] = pd.to_numeric(df["precip"], errors="coerce").fillna(0.0)
```

Cách xử lý này có hai ý nghĩa:

1. Các giá trị lượng mưa hợp lệ được giữ lại dưới dạng số.
2. Các giá trị `"T"` không chuyển được sang số sẽ trở thành `NaN`, sau đó được thay bằng `0.0`.

Trong dữ liệu, có 183 giá trị `"T"` được quy về `0.0`. Đây là lựa chọn thực dụng cho mục tiêu trực quan hóa vì trace precipitation là lượng mưa rất nhỏ. Tuy nhiên, cần hiểu rằng cách xử lý này làm mất thông tin phân biệt giữa “không mưa” và “mưa rất nhỏ”.

Đối với heatmap nhiệt độ, dữ liệu hằng ngày được tổng hợp lên cấp tháng bằng cách nhóm theo `city` và `month`, sau đó tính trung bình `avg_temp`:

```python
monthly_avg = df.groupby(["city", "month"])["avg_temp"].mean()
```

Kết quả được pivot thành ma trận `city × month`, trong đó mỗi ô là nhiệt độ trung bình của một thành phố trong một tháng. Việc pivot là cần thiết vì `seaborn.heatmap` cần dữ liệu dạng ma trận hai chiều.

### 3.2. Tiền xử lý `global_temp.csv`

File `global_temp.csv` có một dòng metadata ở đầu, vì vậy khi đọc dữ liệu cần bỏ qua dòng này:

```python
global_df = pd.read_csv(global_path, skiprows=1)
```

Trong dữ liệu gốc, giá trị thiếu được ký hiệu bằng `"***"`. Các giá trị này không thể dùng trực tiếp cho biểu đồ nên được thay bằng `pd.NA`, sau đó các cột tháng được chuyển sang kiểu số:

```python
global_df = global_df.replace("***", pd.NA)

for col in global_df.columns[1:]:
    global_df[col] = pd.to_numeric(global_df[col], errors="coerce")
```

Sau bước này, các cột tháng `Jan` đến `Dec` có thể được xử lý như dữ liệu định lượng. Dữ liệu sau đó được chuyển từ dạng wide sang dạng long bằng `melt`, ánh xạ tên tháng sang số tháng và pivot lại thành ma trận `Year × MonthNum`.

Quy trình này giúp biểu đồ heatmap thể hiện đúng cấu trúc thời gian: trục dọc là năm, trục ngang là tháng, màu là mức dị thường nhiệt độ. Trong dữ liệu đang dùng, năm 2025 còn thiếu các tháng từ September đến December, nên các ô này được để trống thay vì nội suy. Việc không nội suy là hợp lý vì nội suy có thể tạo ra dữ liệu giả và làm sai lệch nhận xét khoa học.

### 3.3. Tiền xử lý `minnesota_weather.csv`

Bộ dữ liệu Minnesota có năm và tháng nằm ở hai cột riêng biệt: `year` và `mo`. Để vẽ line chart theo thời gian, hai cột này được chuyển thành một cột ngày chuẩn:

```python
df["date"] = pd.to_datetime({
    "year": df["year"],
    "month": df["mo"],
    "day": 1
})
```

Ngày được đặt là ngày đầu tiên của tháng vì dữ liệu có độ phân giải theo tháng, không phải theo ngày. Cách biểu diễn này giúp trục X được xử lý như một chuỗi thời gian liên tục.

Bộ dữ liệu có 719 dòng thay vì 720 dòng nếu tính đủ 6 địa điểm × 10 năm × 12 tháng. Khoảng thiếu tương ứng với Duluth tháng 12/1931. Trong biểu đồ, khoảng thiếu này được giữ nguyên để đường biểu diễn bị ngắt tự nhiên, thay vì tự động điền hoặc nội suy giá trị không có trong dữ liệu.

---

## 4. Mô tả biểu đồ và nhận xét khoa học

### 4.1. Biểu đồ 1 — `weather_heatmap.png`

**Loại biểu đồ:** heatmap.

**Lý giải lựa chọn biểu đồ:** heatmap phù hợp khi cần so sánh một biến định lượng trên hai chiều phân loại. Ở đây, hai chiều phân loại là `city` và `month`, còn biến định lượng là `avg_temp`. So với bảng số thuần túy, heatmap giúp người đọc nhanh chóng nhận ra thành phố nào nóng hơn, tháng nào lạnh hơn và mức độ thay đổi nhiệt độ theo mùa.

**Các biến được mã hóa:**

- Trục X: tháng trong năm, từ 1 đến 12.
- Trục Y: thành phố.
- Màu sắc: nhiệt độ trung bình tháng, đơn vị °F.
- Nhãn trong ô: giá trị nhiệt độ trung bình, làm tròn một chữ số thập phân.

**Nhận xét khoa học:**

Biểu đồ cho thấy sự khác biệt rõ giữa các kiểu khí hậu. Mumbai có nền nhiệt cao nhất và ổn định nhất trong nhóm, với nhiệt độ trung bình toàn kỳ khoảng 80.94°F. Nhiệt độ trung bình tháng của Mumbai dao động từ khoảng 74.7°F vào tháng 1 đến khoảng 86.6°F vào tháng 5, tức biên độ mùa vụ tương đối nhỏ so với Beijing và Chicago.

Beijing và Chicago có tính mùa vụ mạnh hơn. Beijing tăng từ khoảng 25.1°F vào tháng 1 lên khoảng 81.0°F vào tháng 7. Chicago tăng từ khoảng 26.4°F vào tháng 12 lên khoảng 75.3°F vào tháng 7. Biên độ theo tháng của Beijing khoảng 55.9°F, còn Chicago khoảng 49.0°F, phản ánh sự thay đổi nhiệt độ lớn giữa mùa đông và mùa hè.

Auckland và San Diego có biến động nhiệt độ nhẹ hơn. Auckland ấm nhất vào tháng 2 và lạnh nhất vào tháng 7, phù hợp với đặc điểm mùa ở Nam bán cầu. San Diego duy trì nền nhiệt ôn hòa hơn, tăng dần từ đầu năm và đạt mức cao vào tháng 7–8.

### 4.2. Biểu đồ 2 — `weather_scatter.png`

**Loại biểu đồ:** scatter plot đa biến.

**Lý giải lựa chọn biểu đồ:** scatter plot phù hợp để khảo sát quan hệ giữa hai biến định lượng liên tục. Trong biểu đồ này, trục X biểu diễn độ ẩm, trục Y biểu diễn nhiệt độ. Ngoài ra, màu sắc được dùng để phân biệt thành phố và kích thước điểm được dùng để biểu diễn lượng mưa. Nhờ đó, biểu đồ không chỉ mô tả quan hệ hai biến mà còn thể hiện thêm hai chiều thông tin khác.

**Các biến được mã hóa:**

- Trục X: `avg_humidity`, độ ẩm tương đối trung bình ngày, đơn vị %.
- Trục Y: `avg_temp`, nhiệt độ trung bình ngày, đơn vị °F.
- Màu sắc: `city`, tức thành phố quan trắc.
- Kích thước điểm: `precip`, lượng mưa trong ngày, đơn vị inches.
- Mỗi điểm: một quan trắc thời tiết hằng ngày.

**Nhận xét khoa học:**

Biểu đồ cho thấy quan hệ tổng thể giữa độ ẩm và nhiệt độ không phải là quan hệ tuyến tính mạnh. Hệ số tương quan giữa `avg_humidity` và `avg_temp` trên toàn bộ dữ liệu khoảng 0.14, tức là mức liên hệ tuyến tính yếu. Điều này hợp lý vì dữ liệu gộp nhiều thành phố có đặc điểm khí hậu khác nhau; khi các nhóm khí hậu khác nhau được vẽ chung, xu hướng toàn cục có thể bị làm mờ.

Tuy vậy, biểu đồ vẫn cho thấy các cụm khí hậu tương đối rõ. Mumbai tập trung ở vùng nhiệt độ cao, thường quanh 75–90°F, và có nhiều điểm kích thước lớn hơn, cho thấy các ngày có lượng mưa lớn hơn xuất hiện trong điều kiện nóng ẩm. Đây là đặc điểm phù hợp với khí hậu nhiệt đới gió mùa.

Beijing và Chicago có dải nhiệt độ trải rộng hơn, từ mức rất thấp đến mức cao vào mùa hè. Điều này thể hiện biên độ mùa vụ lớn. San Diego và Auckland có cụm điểm hẹp hơn theo trục nhiệt độ, phản ánh nền khí hậu ôn hòa hơn trong giai đoạn dữ liệu.

Cần lưu ý rằng kích thước điểm chỉ mô tả lượng mưa quan sát được trong ngày, không khẳng định nguyên nhân gây mưa. Để kết luận cơ chế khí tượng, cần bổ sung thêm các biến như áp suất, gió, mùa và hoàn lưu khí quyển.

### 4.3. Biểu đồ 3 — `global_temp_heatmap.png`

**Loại biểu đồ:** heatmap chuỗi thời gian năm × tháng.

**Lý giải lựa chọn biểu đồ:** bộ dữ liệu có hai chiều thời gian: năm và tháng. Nếu dùng line chart đơn, biểu đồ có thể quá dày vì có nhiều tháng trong hơn một thế kỷ dữ liệu. Heatmap giúp nén thông tin thành ma trận, từ đó người đọc có thể nhận ra các giai đoạn lạnh hơn hoặc nóng hơn so với mốc cơ sở 1951–1980.

**Các biến được mã hóa:**

- Trục X: tháng, từ January đến December.
- Trục Y: năm, từ 1880 đến 2025.
- Màu sắc: dị thường nhiệt độ, đơn vị °C.
- Thang màu: `coolwarm`, cố định trong khoảng từ -1.5°C đến 1.5°C.

**Nhận xét khoa học:**

Biểu đồ thể hiện xu hướng nóng lên toàn cầu rất rõ. Giai đoạn đầu chuỗi thời gian, đặc biệt trước giữa thế kỷ XX, xuất hiện nhiều ô màu xanh hoặc xám nhạt, tương ứng với dị thường nhiệt độ âm hoặc gần 0 so với mốc 1951–1980. Sau khoảng thập niên 1980, màu đỏ xuất hiện thường xuyên hơn và đậm hơn, cho thấy dị thường nhiệt độ dương ngày càng phổ biến.

Khi tính trung bình các dị thường tháng, giai đoạn trước năm 1980 có giá trị khoảng -0.15°C, trong khi giai đoạn từ năm 1980 trở đi có giá trị khoảng +0.57°C. Từ năm 2000 trở đi, trung bình đạt khoảng +0.78°C; từ năm 2015 trở đi, trung bình đạt khoảng +1.00°C. Các con số này phù hợp với quan sát trực quan: phần dưới của heatmap, tương ứng với các năm gần đây, có nhiều vùng đỏ hơn rõ rệt.

Năm 2024 có dị thường trung bình theo 12 tháng khoảng +1.28°C trong dữ liệu đang dùng và là một trong những hàng màu đỏ đậm nhất trên biểu đồ. Năm 2025 cũng có nhiều tháng dị thường dương cao, nhưng dữ liệu năm này chưa đủ 12 tháng, nên không nên so sánh như một năm hoàn chỉnh.

### 4.4. Biểu đồ 4 — `minnesota_precip_line.png`

**Loại biểu đồ:** line chart nhiều chuỗi.

**Lý giải lựa chọn biểu đồ:** dữ liệu lượng mưa được ghi theo tháng, do đó line chart phù hợp để biểu diễn biến động theo thời gian. Việc dùng màu khác nhau cho từng `site` giúp so sánh đồng thời sáu địa điểm. Đường biểu diễn cũng giúp nhận ra các đỉnh mưa bất thường và các giai đoạn khô hơn.

**Các biến được mã hóa:**

- Trục X: thời gian từ năm 1927 đến 1936.
- Trục Y: lượng mưa tháng, đơn vị inches.
- Màu sắc: địa điểm quan trắc.
- Mỗi đường: chuỗi lượng mưa theo tháng của một địa điểm.

**Nhận xét khoa học:**

Biểu đồ cho thấy lượng mưa ở Minnesota biến động mạnh theo tháng và theo địa điểm. Trung bình toàn bộ dữ liệu là khoảng 1.90 inches/tháng, nhưng có nhiều tháng vượt xa mức này, tạo thành các đỉnh nhọn trên biểu đồ. Điều này phản ánh bản chất lượng mưa: thường biến động mạnh và có thể tập trung vào một số sự kiện mưa lớn.

Xét theo mùa, lượng mưa trung bình thấp hơn vào mùa đông. Tháng 2 có lượng mưa trung bình thấp nhất, khoảng 0.67 inches, trong khi tháng 6 có lượng mưa trung bình cao nhất, khoảng 3.33 inches. Điều này cho thấy lượng mưa trong dữ liệu có xu hướng tăng vào cuối xuân và mùa hè, phù hợp với đặc điểm mưa theo mùa ở vùng nông nghiệp ôn đới.

Theo địa điểm, Duluth và Waseca có lượng mưa trung bình cao hơn các địa điểm còn lại, lần lượt khoảng 2.28 và 2.21 inches/tháng. Crookston có lượng mưa trung bình thấp nhất, khoảng 1.37 inches/tháng. Một điểm cực trị nổi bật là Waseca tháng 8/1935, với lượng mưa 10.11 inches. Đây là giá trị rất cao so với trung bình toàn bộ dữ liệu, nên có thể xem là một sự kiện mưa cực trị cục bộ trong giai đoạn quan sát.

---

## 5. Hạn chế và hướng phát triển

Một hạn chế quan trọng là các bộ dữ liệu có phạm vi thời gian và không gian khác nhau. `weather_data.csv` chỉ bao phủ giai đoạn 2016–2017, vì vậy chỉ phù hợp để mô tả đặc điểm thời tiết trong giai đoạn ngắn, không đủ để kết luận xu hướng khí hậu dài hạn. Ngược lại, `global_temp.csv` có chuỗi thời gian rất dài nhưng ở quy mô toàn cầu, không phản ánh chi tiết khác biệt địa phương.

Một hạn chế khác nằm ở đơn vị đo. Dữ liệu thời tiết thành phố và Minnesota dùng °F và inches, trong khi nhiều báo cáo khoa học thường dùng °C và mm. Nếu mở rộng phân tích, nên quy đổi đơn vị để tăng tính thống nhất và dễ diễn giải.

Việc quy đổi `"T"` thành `0.0` trong cột lượng mưa giúp quá trình vẽ biểu đồ thuận tiện hơn, nhưng làm mất khác biệt giữa không mưa và mưa rất nhỏ. Với các phân tích thủy văn chi tiết hơn, nên giữ riêng một cờ nhị phân để đánh dấu trace precipitation.

Đối với biểu đồ scatter, hiện tượng chồng điểm có thể làm khó quan sát mật độ thật sự của dữ liệu. Có thể cải thiện bằng cách dùng alpha thấp hơn, biểu đồ hexbin hoặc density plot. Đối với line chart Minnesota, có thể bổ sung đường trung bình trượt để làm rõ xu hướng mùa vụ và giảm nhiễu từ các biến động tháng đơn lẻ.

Hướng phát triển tiếp theo gồm:

- Quy đổi toàn bộ đơn vị sang hệ SI.
- Bổ sung thống kê mô tả và kiểm định tương quan.
- Tách biểu đồ theo mùa để phân tích rõ hơn đặc điểm khí hậu.
- Tạo dashboard tương tác bằng Plotly hoặc Streamlit.
- Gắn chú thích cho các điểm cực trị như tháng có lượng mưa cao bất thường.
- So sánh dữ liệu thành phố theo nhóm khí hậu hoặc theo bán cầu.

---
