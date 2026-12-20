// Public web form. This path never receives a row, a spreadsheet ID or a secret from the browser.
function formRequest(input) {
  const kinds = {inquiry:'Tư vấn',quote:'Báo giá',contact:'Liên hệ',newsletter:'Nhận tin'};
  const products = __PUBLIC_PRODUCTS__;
  const routes = __PUBLIC_ROUTES__;
  function field(name, limit=255) {
    const s = input[name] ?? '';
    if (typeof s !== 'string' || s.length > limit || s.includes('\u0000')) throw Error('field');
    return s.trim();
  }
  const kind=field('kind'), page=field('page'), id=field('id');
  if (!Object.prototype.hasOwnProperty.call(kinds,kind) || !routes.includes(page) ||
      !/^[a-f0-9]{32}$/.test(id) || field('website')) throw Error('request');
  const name=field('full_name'), phone=field('phone_number',24).replace(/[ .()-]/g,''), email=field('email',254);
  if (kind!=='newsletter' && (!name || !/^\+?[0-9]{8,15}$/.test(phone))) throw Error('phone');
  if ((kind==='newsletter'||email) && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) throw Error('email');
  const key=field('product_id'), size=field('size');
  if (key && !Object.prototype.hasOwnProperty.call(products,key)) throw Error('product');
  const product=products[key] || ['',[]];
  if (size && !product[1].includes(size)) throw Error('size');
  const cache=CacheService.getScriptCache();
  const contact=(kind==='newsletter'?email.toLowerCase():phone);
  const token=Utilities.base64EncodeWebSafe(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256,contact));
  const previous=cache.get(token);
  if (previous && previous!==id) throw Error('rate');
  cache.put(token,id,15);
  const address=field('address');
  const note=[field('note',1500),address?'Địa chỉ liên hệ: '+address:''].filter(Boolean).join('\n');
  const time=Utilities.formatDate(new Date(),'Asia/Ho_Chi_Minh','dd/MM/yyyy HH:mm:ss');
  return [time,kinds[kind],name,phone,email,product[0],size,field('company'),field('budget'),field('service'),note,page,id];
}
