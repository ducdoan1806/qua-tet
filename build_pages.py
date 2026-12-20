"""Export only the Quatet storefront for GitHub Pages."""
import json
import re
import shutil
from pathlib import Path

import server
import seo

ROOT=Path(__file__).resolve().parent
SRC=ROOT/'public'
OUT=ROOT/'dist'
BASE='/qua-tet'
SITE=seo.SITE
PAGES=ROOT/'pages'
ENDPOINT=(PAGES/'webapp.txt').read_text().strip()
assert re.fullmatch(r'https://script\.google\.com/macros/s/[\w-]+/exec',ENDPOINT)
def paths(text):
    text=text.replace(', /assets/banner-do-vang.jpg',', '+BASE+'/assets/banner-do-vang.jpg')
    text=re.sub(r'''(?<=["'(])/((?:assets|render|products|categories|blog)/|(?:local|gift-showcase)\.js|(?:gift-showcase|catalog|inquiry)\.css)''',BASE+r'/\1',text)
    text=re.sub(r'''(?<=["'])/(goc-tet-viet|lien-he|uu-dai-doanh-nghiep|chinh-sach-[\w-]+|search)(?=["'?#])''',BASE+r'/\1',text)
    text=text.replace('href="/"','href="'+BASE+'/"')
    return re.sub(r'''href="(/qua-tet/(?:products|categories|blog)/[a-z0-9/-]+|/qua-tet/[a-z-]+)(?=["?#])''',lambda m:m.group(0).rstrip('/')+'/',text)

def build():
    if OUT.exists():
        if not (OUT/'.nojekyll').is_file():raise RuntimeError('Please move existing dist first')
        shutil.rmtree(OUT)
    OUT.mkdir()
    (OUT/'.nojekyll').touch()
    for src in SRC.rglob('*'):
        if not src.is_file() or src.name.startswith('.') or src.suffix=='.html':continue
        target=OUT/src.relative_to(SRC)
        target.parent.mkdir(exist_ok=True,parents=True)
        if src.suffix not in ('.js','.css'):
            shutil.copyfile(src,target)
            continue
        text=src.read_text()
        if src.suffix=='.css' or src.name=='local.js':text=paths(text)
        if src.name.startswith('Loader-'):
            assert 'import(r+"/"+n)' in text
            text=text.replace('import(r+"/"+n)','import(r+"'+BASE+'/"+n)')
        if src.name.startswith('common.bundle-'):
            key='var h,m=t.data,v=t.headers,g=t.responseType;'
            assert text.count(key)==1
            text=text.replace(key,key+'if(window.qtReadCatalog(t,e,r))return;')
        if src.name.startswith('SearchResultBinding-'):
            text=text.replace('.innerHTML=u','.textContent=u')
        target.write_text(text)
    for route in server.routes:
        t=paths(server.render_page(route,{}).decode())
        t=re.sub(r'<script id="xIdentityBootstrap">.*?</script>','',t,flags=re.S)
        csp="default-src 'self' data: blob:; script-src 'self' 'unsafe-inline' 'unsafe-eval' blob:; style-src 'self' 'unsafe-inline'; frame-src https://www.google.com; connect-src 'self' https://script.google.com https://script.googleusercontent.com; form-action 'self'; base-uri 'none'"
        t=t.replace('<head>',f'<head><meta http-equiv="Content-Security-Policy" content="{csp}"><script src="{BASE}/pages.js"></script>')
        t=t.replace('x:init="InputSearch"','').replace('data-slug-location="search"','data-slug-location="qua-tet/search/"')
        t=re.sub(r'on:\w+="InputSearch#[^"]+"','',t)
        if '<grid-product' in t:
            t=re.sub(r'<grid-product\b.*?</grid-product>',lambda m:m[0].replace('x:now="ProductItem"','').replace('element-skeleton image-skeleton',''),t,flags=re.S)
            t=t.replace('x:init="GridProduct"','').replace('x:init="NumberStep"','').replace('max="300000"','max="99999999"')
            t=t.replace('on:change="Dropdown#changeSelect_event"','').replace('x:init="Dropdown"','')
            t=t.replace('</grid-product>','</grid-product><script src="'+BASE+'/catalog-data.js"></script>')
        f=OUT/route.lstrip('/')/'index.html'
        f.parent.mkdir(exist_ok=True,parents=True)
        f.write_text(t)
    items={k:{'name':v['name'],'code':v['custom_id'],'date':v['inserted_at'],'prices':[o['retail_price'] for o in v['variations']],
              'card':paths(seo.images(server.cards[k])).replace('element-skeleton image-skeleton','').replace('x:now="ProductItem"','')} for k,v in server.products.items()}
    (OUT/'catalog-data.js').write_text('window.qtCatalog='+json.dumps(dict(items=items,groups=server.groups),ensure_ascii=False)+';')
    (OUT/'pages.js').write_text((PAGES/'pages.js').read_text().replace('__ENDPOINT__',ENDPOINT))
    urls='\n'.join(f'<url><loc>{seo.canonical(r)}</loc></url>' for r in server.routes if seo.indexed(r))
    (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+urls+'\n</urlset>')
    for old in ['cart','checkout']:
        (OUT/old).mkdir()
        (OUT/old/'index.html').write_text(f'<meta charset="utf-8"><meta http-equiv="refresh" content="0;url={BASE}/lien-he/"><a href="{BASE}/lien-he/">Liên hệ</a>')
    print('Pages:',len(server.routes),'Products:',len(items))
if __name__=='__main__':build()
