"""Render searchable HTML and share metadata for both the local site and Pages."""
import json
import re
from html import escape, unescape

SITE = 'https://ducdoan1806.github.io/qua-tet'
THUMB = '/assets/huong-tet-2027.jpg'
PAGES = {
    '/': ('Quà Tết 2027 – Hộp quà, giỏ quà Tết Đinh Mùi', 'Khám phá 50 mẫu hộp quà, giỏ quà Tết Đinh Mùi 2027 cho gia đình và doanh nghiệp. Xem thành phần, giá tham khảo và nhận tư vấn theo ngân sách.'),
    '/goc-tet-viet': ('Góc Tết Việt – Kinh nghiệm chọn và tặng quà Tết', 'Gợi ý chọn quà Tết, gói giỏ quà, viết thiệp và bày bàn trà để đón khách, thăm người thân và tri ân đối tác dịp đầu năm.'),
    '/lien-he': ('Liên hệ tư vấn quà Tết tại Hà Đông, Hà Nội', 'Gọi 0399 898 086 hoặc 0965 589 259 để được tư vấn quà Tết theo nhu cầu. Địa chỉ Hương Tết tại Thanh Bình, Mỗ Lao, Hà Đông, Hà Nội.'),
    '/uu-dai-doanh-nghiep': ('Quà Tết doanh nghiệp 2027 cho khách hàng và đối tác', 'Tham khảo hộp quà Tết tặng nhân viên, khách hàng và đối tác. Để lại số lượng, ngân sách dự kiến và yêu cầu về thiệp để nhận tư vấn.'),
    '/search': ('Tìm kiếm quà Tết', 'Tìm mẫu quà Tết theo tên sản phẩm hoặc mã, sau đó lọc theo khoảng giá.'),
}
CATEGORIES = {
    'all':'Bộ sưu tập quà Tết 2027',
    'hop-dung-qua':'Hộp đựng quà Tết bằng gỗ và giấy',
    'hop-go':'Hộp gỗ đựng quà Tết',
    'hop-giay':'Hộp giấy đựng quà Tết',
    'ruou-vang-hop-da':'Rượu vang hộp da làm quà Tết',
    'gio-qua':'Giỏ quà Tết cho gia đình và đối tác',
    'hop-qua-cao-cap':'Hộp quà Tết cao cấp',
}

def canonical(route):
    return SITE + route.rstrip('/') + '/'

def indexed(route):
    return route != '/search' and not route.startswith('/chinh-sach-')

def clean(text):
    return ' '.join(unescape(re.sub('<[^>]*>', ' ', text)).split())

def shorten(text):
    if len(text) <= 160:
        return text
    prefix=text[:159].rsplit(' ',1)[0]
    if prefix.rfind('.')>95:
        return prefix[:prefix.rfind('.')+1]
    return prefix.rstrip(' ,;–-')+'…'

def images(text):
    def image(m):
        tag=m[0]
        primary=any(s in tag for s in ('id="qt-cover"', 'banner-do-vang.jpg', 'data-article-cover'))
        if ' loading=' not in tag:
            tag=tag.replace('<img', '<img loading="'+('eager' if primary else 'lazy')+'"',1)
        if primary and 'fetchpriority' not in tag:
            tag=tag.replace('<img','<img fetchpriority="high"',1)
        if 'decoding=' not in tag:
            tag=tag.replace('<img','<img decoding="async"',1)
        return tag.replace('data-src=', 'src=').replace('x:visible','')
    return re.sub(r'<img\b[^>]*>',image,text)

def render(text,route,products,groups):
    url=canonical(route)
    kind='WebPage'
    image=THUMB
    extra={}
    name,desc=PAGES.get(route,('',''))
    if route.startswith('/products/'):
        p=next(p for p in products.values() if '/'+p['slug']==route)
        name=p['name'].replace('tết','Tết')
        image=re.search(r'id="qt-cover" src="([^"]+)',text)[1]
        price=f"{min(v['retail_price'] for v in p['variations']):,}".replace(',','.')
        detail=clean(p['short_description'][0]['description'] or p['description'])
        desc=f'{name}. Giá tham khảo từ {price} ₫. {detail}'
        extra['mainEntity']={'@type':'Product','name':name,'sku':p['custom_id'],'image':SITE+image,'description':shorten(detail)}
    elif route.startswith('/categories/'):
        group=route.split('/')[-1]
        name=CATEGORIES[group]
        kind='CollectionPage'
        desc=f'{name} tại Hương Tết. Xem {len(groups[group])} mẫu, so sánh giá tham khảo và tìm hiểu chi tiết từng sản phẩm trước khi nhận tư vấn.'
        text=re.sub(r'(<h1\b[^>]*>)\s*</h1>',lambda m:m[1]+name+'</h1>',text,count=1)
    elif route.startswith('/blog/post/'):
        post=json.JSONDecoder().raw_decode(text.split("article.dispatch('viewPost', ")[1])[0]
        name=post['name']
        desc=clean(post['content'])
        image=post['images'][0]
        kind='BlogPosting'
        extra.update(headline=name,author={'@id':SITE+'/#organization'})
        for key,tag,body in [('Title','h1',escape(name)),('Content','div',post['content'])]:
            pattern=r'(x:init="PostBinding#bind_Post'+key+r'"[^>]*>\s*)<p([^>]*)>\s*</p>'
            text=re.sub(pattern,lambda m:m[1]+'<'+tag+m[2]+'>'+body+'</'+tag+'>',text,count=1)
        text=text.replace('alt="{{image_alt}}"',f'data-article-cover src="{image}" alt="{escape(name)}"')
    elif route=='/lien-he':
        kind='ContactPage'
    elif route=='/goc-tet-viet':
        kind='Blog'
    elif route=='/search':
        text=re.sub(r'(<h1\b[^>]*>)\s*</h1>',lambda m:m[1]+name+'</h1>',text,count=1)
    elif not name:
        name=re.search('<title>(.*?) \\|',text)[1]
        desc=name+' của Hương Tết. Liên hệ để được giải đáp các thắc mắc.'
    title=name+' | Hương Tết'
    desc=shorten(desc)
    page={'@type':kind,'@id':url+'#page','name':name,'url':url,'description':desc,
          'image':SITE+image,'inLanguage':'vi-VN','isPartOf':{'@id':SITE+'/#website'},**extra}
    graph=[{'@type':'Organization','@id':SITE+'/#organization','name':'Hương Tết','url':SITE+'/',
            'telephone':['+84399898086','+84965589259'],'email':'cskh.huongtet@gmail.com',
            'address':'Thanh Bình, Mỗ Lao, Hà Đông, Hà Nội','sameAs':['https://www.facebook.com/lariagift']},
           {'@type':'WebSite','@id':SITE+'/#website','name':'Hương Tết','url':SITE+'/','publisher':{'@id':SITE+'/#organization'}},page]
    if route!='/':
        graph.append({'@type':'BreadcrumbList','itemListElement':[
            {'@type':'ListItem','position':1,'name':'Trang chủ','item':SITE+'/'},
            {'@type':'ListItem','position':2,'name':name,'item':url}]})
    data=json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False).replace('</','<\\/')
    meta={'description':desc,'robots':('index, follow, max-image-preview:large' if indexed(route) else 'noindex, follow'),
          'og:title':title,'og:description':desc,'og:url':url,'og:locale':'vi_VN','og:site_name':'Hương Tết',
          'og:type':'article' if kind=='BlogPosting' else 'website','og:image':SITE+image,
          'og:image:alt':name,'twitter:card':'summary_large_image','twitter:title':title,
          'twitter:description':desc,'twitter:image':SITE+image,'twitter:image:alt':name}
    if image==THUMB:
        meta.update({'og:image:width':'1200','og:image:height':'630','og:image:type':'image/jpeg'})
    tags=[f'<title>{escape(title)}</title>', f'<link rel="canonical" href="{url}">']
    for key,val in meta.items():
        attr='property' if key.startswith('og:') else 'name'
        tags.append(f'<meta {attr}="{key}" content="{escape(val)}">')
    tags.append(f'<script type="application/ld+json">{data}</script>')
    text=re.sub(r'<meta (?:name="(?:keywords|description|robots|googlebot|author|twitter:[^"]+)"|property="og:[^"]+")[^>]*>','',text)
    text=re.sub(r'<title>.*?</title>',lambda m:'\n'.join(tags),text,count=1)
    text=text.replace('inquiry.css?v=contact3','inquiry.css?v=seo1').replace('local.js?v=contact3','local.js?v=seo1')
    text=images(text)
    # Fixed-position popup images can be inside the native lazy-load threshold even while hidden.
    main,marker,popup=text.partition('id="POPUP-nhpr3z0l"')
    popup=re.sub(r'(<img\b[^>]*?) src=',r'\1 data-qt-src=',popup)
    return main+marker+popup
