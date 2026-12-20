"""Prepare the private Apps Script on the owner’s Mac. Never export this script into dist."""
import json
import subprocess
from leads import ROOT, CONFIG

def render(key):
    products=json.loads((ROOT/'data/products.json').read_text())
    items={k:[p['name'],[f['value'] for v in p['variations'] for f in v['fields']]] for k,p in products.items()}
    snippet=(ROOT/'pages/lead.gs').read_text()
    snippet=snippet.replace('__PUBLIC_PRODUCTS__',json.dumps(items,ensure_ascii=False))
    snippet=snippet.replace('__PUBLIC_ROUTES__',(ROOT/'data/routes.json').read_text())
    template=(ROOT/'GoogleSheets.gs').read_text()
    return template.replace('__SERVER_KEY__',key)+'\n'+snippet

if __name__=='__main__':
    key=json.loads(CONFIG.read_text())['key']
    subprocess.run(['pbcopy'],input=render(key).encode(),check=True)
    print('Mã đã sao chép. Dán vào dự án Apps Script riêng đang dùng. Không chia sẻ mã.')
    print('Lưu và chọn Triển khai → Quản lý các bản triển khai → Chỉnh sửa → Phiên bản mới → Triển khai.')
