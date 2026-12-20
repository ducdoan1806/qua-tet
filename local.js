// Catalog navigation and consultation forms. Only the local server contacts Sheets.
(() => {
  const menu = document.querySelector('#MENU-6sdvuaq7 ul');
  if (menu && !menu.querySelector('a[href="/qua-tet/categories/all/"]')) {
    const li = menu.querySelector('li').cloneNode(true);
    li.removeAttribute('id');
    const a = li.querySelector('a');
    a.href = '/qua-tet/categories/all';
    a.textContent = 'Tất cả sản phẩm';
    menu.children[0].after(li);
  }
  const size = document.querySelector('#qt-size');
  size?.addEventListener('change', () => {
    const item = window.useStore('product').state.viewProduct.variations[Number(size.value)];
    const money = n => n.toLocaleString('vi-VN') + ' ₫';
    document.querySelector('.qt-prices b').textContent = money(item.retail_price);
    document.querySelector('.qt-prices del').textContent = money(item.original_price);
  });
  const dialog = document.createElement('dialog');
  dialog.className = 'qt-dialog';
  dialog.setAttribute('aria-labelledby','qt-dialog-heading');
  dialog.innerHTML = `
    <button type="button" class="qt-close" aria-label="Đóng">×</button>
    <p class="qt-brand">HƯƠNG TẾT</p>
    <h2 id="qt-dialog-heading">Nhận tư vấn</h2>
    <p class="qt-model"></p>
    <form data-lead="inquiry" action="/api/leads" method="post">
      <input type="hidden" name="product_id">
      <input type="hidden" name="size">
      <label>Họ và tên *<input name="full_name" autocomplete="name" maxlength="120" placeholder="Nhập họ và tên" required autofocus></label>
      <label>Số điện thoại *<input name="phone_number" type="tel" autocomplete="tel" maxlength="24" placeholder="Nhập số điện thoại" required></label>
      <label>Email <small>(không bắt buộc)</small><input name="email" type="email" autocomplete="email" maxlength="254" placeholder="Địa chỉ email"></label>
      <label>Lời nhắn <small>(không bắt buộc)</small><textarea rows="2" name="note" maxlength="1500" placeholder="Bạn muốn biết thêm điều gì về món quà?"></textarea></label>
      <p class="qt-consent">Hương Tết sử dụng thông tin bạn gửi để liên hệ tư vấn về quà Tết.</p>
      <p role="alert" class="qt-error"></p>
      <button class="qt-request" type="submit">Gửi yêu cầu tư vấn</button>
    </form>
    <div class="qt-confirm" hidden><p role="status"></p><button class="qt-request" type="button">Đóng</button></div>`;
  document.body.append(dialog);
  const form = dialog.querySelector('form');
  const title = dialog.querySelector('h2');
  const model = dialog.querySelector('.qt-model');
  const confirmBox = dialog.querySelector('.qt-confirm');
  const show = () => { if (!dialog.open) dialog.showModal(); };
  function dismiss() {
    if (!form.hasAttribute('aria-busy')) dialog.close();
  }
  dialog.querySelector('.qt-close').onclick = dismiss;
  confirmBox.querySelector('button').onclick = dismiss;
  dialog.addEventListener('cancel',e=>{if(form.hasAttribute('aria-busy')) e.preventDefault()});
  dialog.addEventListener('click',e=>{
    const b = dialog.getBoundingClientRect();
    if(e.target===dialog && (e.clientX<b.left || e.clientX>b.right || e.clientY<b.top || e.clientY>b.bottom)) dismiss();
  });
  document.addEventListener('click', event => {
    const thumb = event.target.closest('[data-qt-image]');
    if (thumb) {
      const cover = document.getElementById('qt-cover');
      cover.src = cover.parentElement.href = thumb.dataset.qtImage;
      document.querySelectorAll('[data-qt-image]').forEach(el=>el.setAttribute('aria-pressed',el===thumb));
      return;
    }
    const button = event.target.closest('[data-inquiry]');
    if (!button) return;
    event.preventDefault();
    const variant = size && (button.closest('.qt-detail') || button.classList.contains('qt-open-form')) ? size.selectedOptions[0].text : '';
    const name = button.dataset.model || '';
    form.reset();
    form.hidden = false;
    confirmBox.hidden = true;
    title.textContent = 'Nhận tư vấn';
    model.hidden = !name;
    model.textContent = [name,variant].filter(Boolean).join(' · ');
    form.elements.product_id.value = button.dataset.inquiry;
    form.elements.namedItem('size').value = variant;
    form.querySelector('.qt-error').textContent = '';
    show();
  });
  const notice = document.createElement('div');
  notice.className='qt-form-error';
  notice.setAttribute('role','alert');
  document.body.append(notice);
  let timer;
  function fail(target, message) {
    if (target === form) form.querySelector('.qt-error').textContent=message;
    else {
      notice.textContent=message;
      clearTimeout(timer);
      timer=setTimeout(()=>{notice.textContent=''},6500);
    }
  }
  window.addEventListener('submit', async event => {
    const target=event.target;
    if (!target.matches('form[data-lead]')) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    if (target.hasAttribute('aria-busy')) return;
    const data=Object.fromEntries(new FormData(target));
    data.kind=target.dataset.lead;
    data.page=location.pathname;
    if (data.phone_number && !/^\+?\d{8,15}$/.test(data.phone_number.replace(/[ .()-]/g,''))) {
      fail(target,'Vui lòng kiểm tra lại số điện thoại.');
      target.elements.phone_number.focus();
      return;
    }
    const submit = target.querySelector('button[type="submit"]');
    const label=submit.textContent;
    target.setAttribute('aria-busy','true');
    submit.disabled=true;
    submit.textContent='Đang gửi…';
    notice.textContent='';
    form.querySelector('.qt-error').textContent='';
    try {
      const res=window.qtSubmitLead ? null : await fetch('/api/leads',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
      const result=res ? await res.json() : await window.qtSubmitLead(data);
      if((res && !res.ok) || !result.success) {
        fail(target,result.message || 'Chưa thể gửi thông tin. Vui lòng thử lại.');
        return;
      }
      target.reset();
      form.hidden=true;
      model.hidden=true;
      confirmBox.hidden=false;
      title.textContent='Cảm ơn bạn!';
      confirmBox.querySelector('p').textContent=data.kind==='newsletter' ? 'Hương Tết đã ghi nhận đăng ký nhận tin của bạn.' : 'Hương Tết đã nhận thông tin và sẽ liên hệ để tư vấn cho bạn.';
      show();
      confirmBox.querySelector('button').focus({preventScroll:true});
    } catch {
      fail(target,'Không thể kết nối. Vui lòng thử lại sau.');
    } finally {
      target.removeAttribute('aria-busy');
      submit.disabled=false;
      submit.textContent=label;
    }
  },true);
})();

// Quick contact links on all pages.
(() => {
  const dock = document.createElement('nav');
  dock.className = 'qt-contact';
  dock.setAttribute('aria-label', 'Liên hệ nhanh');
  const phone = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2a12 12 0 0 0 3.6.6c.6 0 1 .4 1 1V20c0 .6-.4 1-1 1C10.6 21 3 13.4 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.2.2 2.4.6 3.5.1.4 0 .8-.3 1.1z"/></svg>';
  dock.innerHTML = `
    <a href="https://www.facebook.com/lariagift" target="_blank" rel="noopener noreferrer" aria-label="Nhắn tin Facebook"><b>f</b><span>Facebook</span></a>
    <a href="https://zalo.me/0399898086" target="_blank" rel="noopener noreferrer" aria-label="Nhắn tin Zalo"><b>Zalo</b><span>Zalo</span></a>
    <a href="tel:0399898086" aria-label="Gọi 0399 898 086"><b>${phone}<sup>1</sup></b><span>0399 898 086</span></a>
    <a href="tel:0965589259" aria-label="Gọi 0965 589 259"><b>${phone}<sup>2</sup></b><span>0965 589 259</span></a>`;
  const item = document.querySelector('.qt-main-request');
  const open = document.createElement('button');
  open.type = 'button';
  open.className = 'qt-open-form';
  open.setAttribute('aria-label','Mở form tư vấn');
  open.setAttribute('aria-haspopup','dialog');
  open.dataset.inquiry = item?.dataset.inquiry || '';
  open.dataset.model = item?.dataset.model || '';
  open.innerHTML = '<b><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M6 4h12a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2ZM9 2h6v4H9zM8 11h8M8 15h8M8 19h4"/></svg></b><span>Nhận tư vấn</span>';
  dock.prepend(open);
  document.body.append(dock);
})();

// Only load suggested products when the search panel is opened.
(() => {
  function prepareSearch(event) {
    if (!event.target.closest('#MENU-ITEM-9afwptyw,#RECT-1jprhmgi,input-search')) return;
    for (const img of document.querySelectorAll('img[data-qt-src]')) {
      img.src = img.dataset.qtSrc;
      delete img.dataset.qtSrc;
    }
    document.removeEventListener('click',prepareSearch,true);
    document.removeEventListener('focusin',prepareSearch,true);
  }
  document.addEventListener('click',prepareSearch,true);
  document.addEventListener('focusin',prepareSearch,true);
})();
