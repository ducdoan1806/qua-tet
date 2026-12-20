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
    const variant = size && button.closest('.qt-detail') ? size.selectedOptions[0].text : '';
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
