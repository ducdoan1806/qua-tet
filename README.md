# Hương Tết

Giao diện [Hương Tết](https://huong-tet.webcake.me/) với 50 sản phẩm nhập từ [Hộp Quà Tết Đẹp](https://hopquatetdep.com/shop-2/).

## GitHub Pages

[Bản xem trực tuyến](https://ducdoan1806.github.io/qua-tet/) phục vụ các tệp tĩnh từ nhánh `gh-pages`. Nhánh `main` chứa mã nguồn. Tìm kiếm, sắp xếp, lọc giá và phân trang chạy trên trình duyệt.

Để xuất bản sau khi chỉnh sửa, lưu thay đổi trên nhánh main, chạy `git push origin main` rồi chạy `python3 -B publish_pages.py`. Lệnh này tạo thư mục dist và chỉ xuất bản nội dung tĩnh. Có thể chạy riêng `python3 -B build_pages.py` để kiểm tra bản xuất trước.

### Biểu mẫu trên trang công khai

Máy chủ cục bộ gửi yêu cầu có chữ ký. Phiên bản Pages gửi trực tiếp đến địa chỉ ứng dụng web công khai trong `pages/webapp.txt`. Ứng dụng kiểm tra trường dữ liệu, mã sản phẩm và trang, giới hạn tần suất theo liên hệ, rồi ghi vào bảng tính riêng tư. Trình duyệt chỉ báo thành công khi nhận mã xác nhận khớp. Bản Pages cần Internet và không lưu yêu cầu chưa gửi được vào máy người xem.

Để cập nhật ứng dụng Google đang dùng, nhấp đúp `Cap-nhat-Pages.command` trên máy đã cấu hình. Trong dự án Apps Script **riêng tư**, thay nội dung tệp mã bằng nội dung vừa sao chép và lưu. Chọn **Triển khai → Quản lý các bản triển khai → Chỉnh sửa → Phiên bản mới → Triển khai** để giữ nguyên URL. Lặp lại khi danh mục hoặc đường dẫn thay đổi. Tuyệt đối không đưa mã đã điền khóa vào kho Git hoặc trình duyệt của khách.

## Chạy trên macOS

Nhấp đúp vào `Mo-Quatet.command` để khởi động máy chủ bằng Python 3 và mở trang chủ. Có thể dùng Terminal trong thư mục dự án.

```sh
cd ~/Projects/Quatet
python3 server.py
```

Truy cập [trang chủ trên máy](http://127.0.0.1:8765/). Nhấn Control + C trong Terminal để dừng. Nếu cổng đang bận, chạy `python3 server.py 8790` rồi mở [cổng 8790](http://127.0.0.1:8790/). Máy chủ chỉ lắng nghe trên máy này. Do trang dùng đường dẫn từ gốc và tải dữ liệu động, hãy mở qua máy chủ.

## Nội dung

- 71 đường dẫn trong [data/routes.json](data/routes.json) gồm trang chủ, 50 sản phẩm, 7 danh mục, 6 bài viết, Góc Tết Việt, liên hệ, quà doanh nghiệp, 3 trang chính sách cũ và tìm kiếm. Đường dẫn giỏ hàng và thanh toán cũ chuyển đến trang liên hệ.
- [public/index.html](public/index.html) là trang chủ. Các trang con nằm tại `public/<đường-dẫn>/index.html`.
- `public/assets/` chứa ảnh, phông chữ, CSS và thư viện. `public/render/` chứa mã JavaScript do Webcake xuất bản. `data/` lưu dữ liệu công khai và mẫu hiển thị sản phẩm.
- [server.py](server.py) phục vụ các trang và mô phỏng một số truy vấn đọc bằng dữ liệu đã tải. Có thể thử [tìm kiếm](http://127.0.0.1:8765/search?q=BK02), [nhóm sản phẩm thứ hai](http://127.0.0.1:8765/categories/all?page=2) và [nhóm thứ ba](http://127.0.0.1:8765/categories/all?page=3).

## Danh mục đã nhập

[Tất cả sản phẩm](http://127.0.0.1:8765/categories/all) gồm 5 trang. Trang chủ giới thiệu một số mẫu mới. Phần lọc ở trang sản phẩm có các nhóm sau.

- [Rượu vang hộp da](http://127.0.0.1:8765/categories/ruou-vang-hop-da) gồm 21 mẫu.
- [Hộp quà cao cấp](http://127.0.0.1:8765/categories/hop-qua-cao-cap) gồm 15 mẫu.
- [Giỏ quà](http://127.0.0.1:8765/categories/gio-qua) gồm 7 mẫu.
- [Hộp đựng quà](http://127.0.0.1:8765/categories/hop-dung-qua) gồm 6 mẫu hộp gỗ và 1 mẫu hộp giấy. Ba mẫu hộp gỗ có hai lựa chọn kích thước với giá riêng.

Trong [data/products.json](data/products.json), mỗi sản phẩm nhập có mã nội bộ bắt đầu bằng `HQT-`, mã nguồn `source_id` và liên kết `source_url`. Giá bán và giá gốc nằm trong `variations`. Thư mục `public/assets/hopquatetdep/` chứa 116 ảnh JPEG. Các liên kết tư vấn trong mô tả trỏ tới trang liên hệ của dự án.

## Giới hạn

Đây là bản chụp tại thời điểm tải. Dữ liệu và giá không tự cập nhật. Các trang HTML và tệp JSON lưu nội dung riêng nên cần sửa đồng bộ khi thay đổi sản phẩm. Không có mã nguồn máy chủ, cơ sở dữ liệu riêng hoặc trình quản trị Webcake.

Website trưng bày sản phẩm và giá tham khảo. Bản đồ Google ở trang liên hệ cần Internet. Slide trang chủ giới thiệu giỏ BK07, vang Ý hộp da số 18, hộp BK15 và hộp gỗ Én Xuân.

## Kết nối DATA Tết một lần

Các form tư vấn, báo giá, liên hệ và nhận tin cùng ghi vào [DATA Tết](https://docs.google.com/spreadsheets/d/1ZUn9oTTzrkc42xMBY0tRikFTYQRO9WbnVF53EPHJbCQ/edit#gid=0), trang có mã 0. Giữ nguyên thứ tự và tiêu đề A1 đến M1. Mỗi yêu cầu có một mã riêng để tránh ghi trùng khi máy chủ gửi lại. Thời gian là giờ Việt Nam. Đăng ký nhận tin chỉ lưu email, chưa có dịch vụ tự gửi bản tin.

1. Nhấp đúp vào `Ket-noi-Google-Sheets.command` trên máy chạy website. Chương trình mở Apps Script và sao chép mã có khóa riêng vào bộ nhớ tạm. Dùng tài khoản Google có quyền chỉnh sửa bảng.
2. Trong [Apps Script](https://script.google.com/home), chọn **Dự án mới**. Đặt tên Quatet riêng. Giữ dự án này riêng tư. Dán bằng ⌘V vào tệp mã trống, lưu bằng ⌘S. Dùng một dự án độc lập để người chỉnh sửa bảng không tự động có quyền xem khóa.
3. Chọn **Triển khai → Tùy chọn triển khai mới → Ứng dụng web**. Chọn thực thi dưới dạng **Tôi**, cho phép **Bất kỳ ai** truy cập ứng dụng web. Chỉ ứng dụng web nhận yêu cầu từ bên ngoài. Giữ bảng tính riêng tư và chỉ chia sẻ cho người cần xử lý thông tin khách. Mã kiểm tra chữ ký trước khi ghi.
4. Triển khai và cấp quyền cho Google. Sao chép URL ứng dụng web kết thúc bằng `/exec`, dán vào cửa sổ Terminal của bước 1 rồi nhấn Enter. Chương trình kiểm tra kết nối và hàng tiêu đề trước khi lưu cấu hình.
5. Khi máy chủ đang chạy, thử gửi form và kiểm tra dòng mới trong bảng. Nếu chưa kết nối hoặc có lỗi, yêu cầu nằm trong `private/pending/`. Máy chủ tự thử lại sau 45 giây và khi có yêu cầu mới. Mỗi tệp chờ chỉ được xóa sau khi Google xác nhận đúng mã yêu cầu.

Giữ kín thư mục `private/` chứa thông tin khách đang chờ đồng bộ và khóa kết nối. Không chia sẻ hay đưa thư mục này vào Git. Chạy trang bằng `server.py` để xử lý form. Chỉ phục vụ các tệp tĩnh từ `public/` sẽ không thu được dữ liệu. Nếu chuyển sang máy chủ khác, cần bảo đảm có vùng lưu trữ riêng bền vững và cấu hình kết nối cho máy đó.
