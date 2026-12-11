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

### Chỉnh giao diện SCSS

Sửa [outing.scss](app/static/outing.scss). Flask phục vụ [outing.css](app/static/outing.css) đã biên dịch. Sau khi sửa SCSS, dùng Node.js để biên dịch lại CSS từ thư mục gốc.

```powershell
npx --yes sass@1.97.3 --no-source-map app/static/outing.scss app/static/outing.css
```
