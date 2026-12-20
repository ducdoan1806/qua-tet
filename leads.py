"""Temporary outbox for customer requests. Nothing in this directory is served."""
import hashlib
import hmac
import json
import os
import re
import threading
import uuid
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PRIVATE = ROOT / 'private'
OUTBOX = PRIVATE / 'pending'
CONFIG = PRIVATE / 'sheets.json'
SHEET_ID = '1ZUn9oTTzrkc42xMBY0tRikFTYQRO9WbnVF53EPHJbCQ'
TYPES = {'inquiry':'Tư vấn', 'quote':'Báo giá', 'contact':'Liên hệ', 'newsletter':'Nhận tin'}
WAKE = threading.Event()

def save_json(path, value):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    with open(os.open(tmp, os.O_WRONLY|os.O_CREAT|os.O_TRUNC, 0o600), 'w', encoding='utf8') as file:
        json.dump(value, file, ensure_ascii=False)
        file.flush()
        os.fsync(file.fileno())
    os.replace(tmp, path)

def row_for(data, products, routes):
    if not isinstance(data,dict):
        raise ValueError('Yêu cầu không hợp lệ.')
    def field(key, limit=255):
        v = data.get(key, '')
        if not isinstance(v,str) or len(v)>limit or '\x00' in v:
            raise ValueError('Vui lòng kiểm tra độ dài thông tin.')
        return v.strip()
    kind = field('kind')
    page = field('page').rstrip('/') or '/'
    if kind not in TYPES or page not in routes:
        raise ValueError('Trang gửi không hợp lệ.')
    name = field('full_name')
    phone = re.sub(r'[ .()-]','',field('phone_number',24))
    email = field('email',254)
    if kind!='newsletter' and (not name or not re.fullmatch(r'\+?[0-9]{8,15}',phone)):
        raise ValueError('Vui lòng điền họ tên và số điện thoại hợp lệ.')
    if (kind=='newsletter' or email) and not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email):
        raise ValueError('Vui lòng kiểm tra email.')
    product_id = field('product_id')
    product = products.get(product_id)
    size = field('size')
    if product_id and product is None:
        raise ValueError('Không tìm thấy sản phẩm.')
    if size and (not product or size not in {f['value'] for v in product['variations'] for f in v['fields']}):
        raise ValueError('Vui lòng kiểm tra kích thước.')
    note=field('note',1500)
    address=field('address')
    if address:
        note = (note+'\nĐịa chỉ liên hệ: '+address).strip()
    return [datetime.now(timezone(timedelta(hours=7))).strftime('%d/%m/%Y %H:%M:%S'),
            TYPES[kind], name, phone, email, product['name'] if product else '', size,
            field('company'),field('budget'),field('service'),note,page,uuid.uuid4().hex]

def enqueue(row):
    PRIVATE.mkdir(mode=0o700,exist_ok=True)
    save_json(OUTBOX/(row[-1]+'.json'),row)
    WAKE.set()

def send(config,row=None):
    if not re.fullmatch(r'https://script\.google\.com/macros/s/[A-Za-z0-9_-]+/exec',config['url']):
        raise ValueError('URL triển khai không hợp lệ.')
    payload = json.dumps({'sheet':SHEET_ID,'row':row},ensure_ascii=False).encode('utf8')
    signature = hmac.new(config['key'].encode(),payload,hashlib.sha256).hexdigest()
    body = json.dumps({'payload':payload.decode('utf8'),'signature':signature}).encode()
    req = urllib.request.Request(config['url'],body,headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=20) as res:
        result=json.loads(res.read(4096))
    if result.get('ok') is not True or result.get('id')!=(row[-1] if row else SHEET_ID):
        raise ValueError('Google chưa xác nhận ghi dữ liệu.')

def sync():
    if not CONFIG.is_file():return
    config=json.loads(CONFIG.read_text(encoding='utf8'))
    for path in sorted(OUTBOX.glob('*.json'),key=lambda f:f.stat().st_mtime):
        row=json.loads(path.read_text(encoding='utf8'))
        send(config,row)
        path.unlink()

def worker():
    while True:
        WAKE.clear()
        try:sync()
        except Exception:
            print('Chưa đồng bộ được với DATA Tết. Máy chủ sẽ tự thử lại.',flush=True)
        WAKE.wait(45)
