"""Serve the Hương Tết mirror on loopback using Python's standard library."""
import json
import re
import sys
import threading
import leads
import seo
import unicodedata
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl, unquote, urlencode
from html import escape
from mimetypes import guess_type

ROOT = Path(__file__).resolve().parent
WEB = ROOT / 'public'

def read(name):
    return json.loads((ROOT / 'data' / (name + '.json')).read_text(encoding='utf-8'))

products, groups, cards, slides, routes = map(read, ['products', 'groups', 'cards', 'slides', 'routes'])

def normalize(value):
    return ''.join(c for c in unicodedata.normalize('NFD', str(value).lower().replace('đ','d'))
                   if not unicodedata.combining(c))

def price(key):
    return products[key]['variations'][0]['retail_price']

def listing(query, group='all', page=1, limit=9, slider=False):
    ids = groups.get(group, groups['all']).copy()
    term = normalize(query.get('q','')).strip()
    if term:
        ids = [key for key in ids if term in normalize(products[key]['name']+' '+str(products[key].get('custom_id') or ''))]
    order = query.get('sort_by')
    if order in ('price_ascending','price_descending'):
        ids.sort(key=price, reverse=order.endswith('descending'))
    if order == 'created_descending':
        ids.sort(key=lambda key: products[key]['inserted_at'], reverse=True)
    low, high = 0, float('inf')
    for name,val in query.items():
        if not name.startswith('filter') or 'price' not in name:
            continue
        values = [int(x) for x in re.findall(r'\d{1,15}',str(val))]
        if len(values)==2:
            low, high = values
        elif values:
            if 'max' in name or name.endswith('lte'):
                high = values[0]
            else:
                low = values[0]
    ids = [k for k in ids if any(low <= v['retail_price'] <= high for v in products[k]['variations'])]
    limit = max(1,min(limit,len(products)))
    pages = max(1,(len(ids)+limit-1)//limit)
    page = min(max(1,page),pages)
    start = (page-1)*limit
    keys = ids[start:start+limit]
    templates = slides if slider else cards
    body = ''.join(re.sub('data-index="[0-9]+"',f'data-index="{i}"',templates[key])
                   for i,key in enumerate(keys,start+1))
    body = seo.images(body)
    empty = '' if ids else '<div class="empty-layout-product">Không tìm thấy sản phẩm</div>'
    controls = ''
    if not slider:
        params = {k:v for k,v in query.items() if k in ('sort_by','q') or k.startswith('filter.')}
        controls = '<nav class="qt-pages" aria-label="Trang sản phẩm">'
        if pages>1:
            for n in range(1,pages+1):
                link = escape(urlencode(dict(params,page=n)))
                active = ' aria-current="page"' if n==page else ''
                controls += f'<a href="?{link}"{active}>{n}</a>'
        controls += f'<span>{len(ids)} sản phẩm</span></nav>'
    dom = empty + '<div class="grid-product--wrapper flex-1">' + body + '</div><div class="loaded-action">' + controls + '</div>'
    return {'data':{'count':len(ids),'products':[products[k] for k in keys]}, 'dom':dom}

def render_page(route, params):
    return seo.render(render_content(route,params).decode(),route,products,groups).encode()

def render_content(route, params):
    content = (WEB / route.lstrip('/') / 'index.html').read_bytes()
    if not (route == '/search' or route.startswith('/categories/')):
        return content
    text = content.decode()
    if len(params.get('page',''))>12: params.pop('page',None)
    page = int(re.match(r'\d+', params.get('page',''))[0]) if re.match(r'\d+', params.get('page','')) else 1
    view = listing(params,route.split('/')[-1],page,12)
    count = view['data']['count']
    text = re.sub(r'(<grid-product\b[^>]*>).*?</grid-product>',lambda m:m[1]+view['dom']+'</grid-product>',text,flags=re.S)
    def update(match):
        data = json.loads(match[2])
        for key,item in data.items():
            if key.startswith('GRID-PRODUCT'):
                item.update(count=count,total_page=(count+11)//12)
                item['params'].update(page=page,current_index=min(page*12,count))
        return match[1]+json.dumps(data,ensure_ascii=False).replace('</','<\\/')+match[3]
    return re.sub('(<script type="x/json">)(.*?)(</script>)',update,text,flags=re.S).encode()

class LocalHTTPServer(ThreadingHTTPServer):
    request_queue_size = 128

class Server(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def send(self, body, mime='application/json', status=200):
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Content-Security-Policy',"default-src 'self' data: blob:; script-src 'self' 'unsafe-inline' 'unsafe-eval' blob:; style-src 'self' 'unsafe-inline'; frame-src https://www.google.com; connect-src 'self'; form-action 'self'; base-uri 'self'")
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)

    def result(self, data):
        self.send(json.dumps({'success':True,'data':data},ensure_ascii=False).encode())

    def do_GET(self):
        url = urlsplit(self.path)
        path = unquote(url.path).rstrip('/') or '/'
        if path in ('/cart','/checkout'):
            self.send_response(303)
            self.send_header('Location','/lien-he')
            self.send_header('Content-Length','0')
            self.end_headers()
            return
        if path in routes:
            return self.send(render_page(path,dict(parse_qsl(url.query))), 'text/html; charset=utf-8')
        if path.startswith('/view/products/'):
            return self.result(products.get(path.split('/')[-1]))
        file = (WEB/path.lstrip('/')).resolve()
        if WEB in file.parents and file.is_file():
            return self.send(file.read_bytes(),guess_type(file.name)[0] or 'application/octet-stream')
        self.send_error(404)

    do_HEAD = do_GET

    def do_POST(self):
        path = urlsplit(self.path).path
        try:
            size=int(self.headers.get('Content-Length','0'))
            if size<0:raise ValueError
        except ValueError:
            self.close_connection=True
            return self.send_error(400)
        if path=='/api/leads':
            self.close_connection=True
            if (self.headers.get_content_type()!='application/json'
                or self.headers.get('Sec-Fetch-Site','same-origin')!='same-origin'
                or urlsplit(self.headers.get('Origin','')).netloc!=self.headers.get('Host')):
                return self.send_error(403)
            if size>24000:return self.send_error(413)
            try:
                data=json.loads(self.rfile.read(size))
                row=leads.row_for(data,products,routes)
                leads.enqueue(row)
            except (ValueError,UnicodeError) as exc:
                message='Dữ liệu không hợp lệ.' if isinstance(exc,(json.JSONDecodeError,UnicodeError)) else str(exc)
                return self.send(json.dumps({'success':False,'message':message}).encode(),status=400)
            except OSError:
                return self.send(b'{"success":false}',status=503)
            return self.send(b'{"success":true,"queued":true}',status=202)
        if size > 2000000:
            return self.send_error(413)
        try:
            body = json.loads(self.rfile.read(size) or b'{}')
            if path == '/view/products':
                query = body.get('query') or {}
                return self.result(listing(query,query.get('category_slug','all'),
                                  int(body.get('page') or 1),int(body.get('limit') or 9),
                                  bool(body.get('is_slider_product'))))
            if path == '/view/get_product_by_ids':
                return self.result([products[i] for i in body.get('ids',[]) if i in products])
            if path == '/popups':
                return self.result({'events':[],'json':'{}','popups':[]})
            if path in ('/view/check_discount_items','/view/find_discount',
                        '/view/find_combo_availability','/view/find_coupons',
                        '/view/get_bonus_product_promo','/view/get_product_bonus_by_products'):
                return self.result([])
        except (ValueError, TypeError, AttributeError):
            return self.send_error(400)
        self.send(b'{"success":false,"message":"Local preview only"}',status=403)

if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv)>1 else 8765
    with LocalHTTPServer(('127.0.0.1',port),Server) as server:
        threading.Thread(target=leads.worker,daemon=True).start()
        if not leads.CONFIG.exists():print('Chạy Ket-noi-Google-Sheets.command để đồng bộ yêu cầu vào DATA Tết.',flush=True)
        print(f'Hương Tết  http://127.0.0.1:{port}/', flush=True)
        if '--open' in sys.argv[2:]:
            import webbrowser
            webbrowser.open(f'http://127.0.0.1:{port}/')
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
