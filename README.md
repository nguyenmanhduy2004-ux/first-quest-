# first-quest
đây là lần đầu tôi dùng github
this is the first time i use github... this is my school project

## App outing_checker

Nhập mã bưu điện ở Nhật để tra cứu dự báo thời tiết 7 ngày, chỉ số UV và PM2.5.

### Chạy trên máy

Từ thư mục gốc của repo, chạy các lệnh sau.

```powershell
python -m pip install flask requests
python run.py
```

Mở `http://127.0.0.1:5000` và nhập mã `150-0002` để thử.

### Bản đồ Google Maps

Trang kết quả có nút **Google マップで開く** để mở đúng điểm lấy dự báo. Ghim dùng tọa độ của điểm dự báo, kể cả khi app chọn thủ phủ làm vị trí dự phòng.

Để nhúng bản đồ tương tác vào trang, bật **Maps JavaScript API** và cấu hình khóa dành cho trình duyệt trước khi chạy Flask.

```powershell
$env:GOOGLE_MAPS_API_KEY = 'YOUR_RESTRICTED_BROWSER_KEY'
python run.py
```

Giới hạn key theo website chạy app (ví dụ `http://127.0.0.1:5000/*` khi chạy trên máy) và theo Maps JavaScript API. Đặt `GOOGLE_MAPS_MAP_ID` thành map ID của bạn khi triển khai. Mặc định app dùng `DEMO_MAP_ID` để thử. [Thiết lập Google Maps API](https://developers.google.com/maps/documentation/javascript/get-api-key)

### Chỉnh giao diện SCSS

Sửa [outing.scss](app/static/outing.scss). Flask phục vụ [outing.css](app/static/outing.css) đã biên dịch. Sau khi sửa SCSS, dùng Node.js để biên dịch lại CSS từ thư mục gốc.

```powershell
npx --yes sass@1.97.3 --no-source-map app/static/outing.scss app/static/outing.css
```
