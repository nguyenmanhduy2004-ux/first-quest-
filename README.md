# outing_checker

[![CI](https://github.com/nguyenmanhduy2004-ux/first-quest-/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/nguyenmanhduy2004-ux/first-quest-/actions/workflows/ci.yml)

**おでかけ先チェッカー** là app tra thời tiết theo mã bưu điện ở Nhật. Nhập một mã để xem dự báo 7 ngày, PM2.5, chỉ số UV và vị trí lấy dự báo trên Google Maps.

## Chạy trên máy

Trong VS Code, mở thư mục repo và chọn môi trường Python từ mục **Python: Select Interpreter**. Sau đó chạy các lệnh sau trong Terminal của môi trường đó. CI kiểm tra với Python 3.13.

```bash
python -m pip install -r requirements.txt
python run.py
```

Mở [http://127.0.0.1:5000](http://127.0.0.1:5000/) và thử `150-0002` để xem dự báo cho Shibuya, Tokyo. Mã có hoặc không có dấu gạch nối đều dùng được.

## Bản đồ Google Maps

Ghim đánh dấu đúng tọa độ dùng để lấy dự báo, kể cả khi app phải dùng thủ phủ làm điểm dự phòng. Nút **Google マップで開く** mở điểm đó trực tiếp trên Google Maps.

Để nhúng bản đồ vào trang, bật Maps JavaScript API và đặt key trong Terminal trước khi chạy Flask.

```powershell
$env:GOOGLE_MAPS_API_KEY = 'YOUR_RESTRICTED_BROWSER_KEY'
python run.py
```

Giới hạn key theo Maps JavaScript API và địa chỉ web của app, ví dụ `http://127.0.0.1:5000/*`. Khi triển khai, đặt `GOOGLE_MAPS_MAP_ID` thành map ID của bạn. Mặc định app dùng `DEMO_MAP_ID` để thử. [Cách cấu hình Google Maps](https://developers.google.com/maps/documentation/javascript/get-api-key)

## Phát triển

| Vị trí | Nội dung |
| --- | --- |
| [`app/views/`](app/views/) | Xử lý biểu mẫu và trang kết quả |
| [`app/api_client.py`](app/api_client.py) | Tra địa chỉ, tọa độ, dự báo và chất lượng không khí |
| [`app/templates/`](app/templates/) | Giao diện Jinja |
| [`app/static/`](app/static/) | SCSS, CSS đã biên dịch và JavaScript bản đồ |
| [`tests/`](tests/) | Kiểm thử Flask với phản hồi API mô phỏng |

Chạy kiểm thử cục bộ.

```bash
python -m unittest discover -s tests -v
```

Nếu sửa [`outing.scss`](app/static/outing.scss), dùng Node.js để tạo lại CSS mà Flask phục vụ.

```bash
npx --yes sass@1.97.3 --no-source-map app/static/outing.scss app/static/outing.css
```

GitHub Actions chạy kiểm thử, kiểm tra cú pháp JavaScript và đối chiếu CSS với SCSS khi push vào `main` hoặc mở pull request. Khi triển khai app, đặt `FLASK_SECRET_KEY` thành chuỗi ngẫu nhiên riêng để các tiến trình Flask dùng cùng một khóa phiên.

## Gửi thay đổi

1. Tạo nhánh từ `main` để làm việc.
2. Kiểm thử thay đổi và đẩy nhánh lên GitHub.
3. Mở pull request về `main`, ghi nội dung đã sửa và kết quả kiểm thử theo [mẫu pull request](.github/pull_request_template.md). Dùng chế độ **Draft** khi còn đang làm.
4. Kiểm tra **Files changed** và kết quả CI trước khi gộp.

## Nguồn dữ liệu

- [Zipcloud](https://zipcloud.ibsnet.co.jp/) cung cấp địa chỉ từ mã bưu điện.
- [Open-Meteo](https://open-meteo.com/) cung cấp dữ liệu thời tiết và chất lượng không khí theo CC BY 4.0.
- [Google Maps Platform](https://developers.google.com/maps/documentation/javascript) cung cấp bản đồ.

## Về dự án

> đây là lần đầu tôi dùng github
> this is the first time i use github... this is my school project