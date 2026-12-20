"""Interactive one-time connection from this Mac to the owner's spreadsheet."""
import json, secrets, subprocess, webbrowser
from leads import CONFIG, send, save_json
from pages_script import render

def setup():
    pending=CONFIG.with_name('setup.json')
    if CONFIG.is_file():
        key=json.loads(CONFIG.read_text())['key']
    elif pending.is_file():
        key=json.loads(pending.read_text())['key']
    else:
        key=secrets.token_hex(32)
        save_json(pending,{'key':key})
    script=render(key)
    subprocess.run(['pbcopy'],input=script.encode(),check=True)
    print("""Mã kết nối riêng đã được sao chép. Không chia sẻ mã này.
1. Trong Apps Script, chọn tài khoản có quyền sửa DATA Tết. Bấm Dự án mới.
   Đặt tên Quatet riêng và giữ dự án này riêng tư.
2. Tạo tệp mã mới hoặc thay nội dung mẫu trống bằng ⌘V, rồi nhấn ⌘S.
3. Chọn Triển khai → Tùy chọn triển khai mới → Ứng dụng web.
4. Chọn Thực thi dưới dạng Tôi và Người có quyền truy cập là Bất kỳ ai.
   Ứng dụng nhận form công khai và các yêu cầu có chữ ký của Quatet. Không chia sẻ công khai bảng tính.
5. Nhấn Triển khai, cấp quyền Google rồi sao chép URL ứng dụng web có đuôi /exec.
""")
    webbrowser.open('https://script.google.com/home')
    while True:
        url=input('Dán URL ứng dụng web vào đây rồi nhấn Enter (để trống để thoát)\n').strip()
        if not url:return
        current=CONFIG if CONFIG.is_file() else pending
        if not current.is_file() or json.loads(current.read_text())['key']!=key:
            print('Khóa đã đổi. Mở lại Ket-noi-Google-Sheets.command để dùng khóa mới.')
            return
        config={'url':url,'key':key}
        try:send(config)
        except Exception:
            print('Chưa xác nhận được kết nối. Kiểm tra URL, quyền triển khai, mã và tiêu đề A1:M1.')
            continue
        save_json(CONFIG,config)
        if pending.exists():pending.unlink()
        print('Đã xác nhận DATA Tết, gid=0. Khi website chạy, máy chủ sẽ tự gửi các yêu cầu đang chờ.')
        input('Nhấn Enter để đóng.')
        return

if __name__=='__main__':setup()
