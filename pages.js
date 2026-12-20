// Static storefront for /qua-tet/. The signed Python endpoint stays local.
(() => {
  const base='/qua-tet';
  const route=location.pathname.slice(base.length).replace(/\/$/,'') || '/';
  const params=new URLSearchParams(location.search);
  const normal=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/đ/g,'d');
  window.qtReadCatalog=(config,resolve,reject)=>{
    const path=new URL(config.url,location.href).pathname;
    if(!path.startsWith('/view/') && path!='/popups')return false;
    let data=path==='/popups'?{events:[],json:'{}',popups:[]}:[];
    if(path==='/view/products')data={data:{count:0,products:[]},dom:''};
    resolve({status:200,statusText:'OK',config,headers:{},data:{success:true,data}});
    return true;
  };
  document.addEventListener('DOMContentLoaded',()=>{
    for (const form of document.querySelectorAll('form[data-lead]')){
      const trap=document.createElement('input');
      trap.name='website';
      trap.tabIndex=-1;
      trap.autocomplete='off';
      trap.hidden=true;
      form.append(trap);
    }
  });
  window.qtSubmitLead=async data=>{
    const id=crypto.randomUUID().replace(/-/g,'');
    const res=await fetch('https://script.google.com/macros/s/AKfycbz3jedNWNMVt1q0FcfrU4CC3C-FZytOKLOHcLmCN-YzJe9jeHhIOgxTS0CNzWAkl8w/exec',{
      method:'POST',credentials:'omit',referrerPolicy:'no-referrer',
      headers:{'Content-Type':'text/plain;charset=UTF-8'},
      body:JSON.stringify({source:'qua-tet-pages',...data,page:route,id})
    });
    const result=await res.json();
    return {success:res.ok && result.ok===true && result.id===id,
            message:result.message||'Chưa gửi được yêu cầu. Vui lòng thử lại sau.'};
  };
  function search(input){
    const q=input.value.trim();
    if(q)location.assign(base+'/search/?q='+encodeURIComponent(q));
  }
  document.addEventListener('keydown',e=>{
    if(e.key==='Enter' && e.target.matches('.input-search--input') && !e.isComposing){
      e.preventDefault();
      search(e.target);
    }
  },true);
  document.addEventListener('click',e=>{
    const area=e.target.closest('input-search');
    if(!area)return;
    const input=area.querySelector('input');
    if(e.target.closest('.input-search--icon'))search(input);
    if(e.target.closest('.btn-close')){input.value='';input.focus()}
  },true);
  function draw(grid){
    const {groups,items}=window.qtCatalog;
    const group=route.split('/').pop();
    const term=normal(params.get('q')||'').trim();
    const low=Number(params.get('min')||0);
    const high=Number(params.get('max')||Infinity);
    const order=params.get('sort_by');
    const ids=(groups[group]||groups.all).filter(id=>{
      const p=items[id];
      return normal(p.name+' '+(p.code||'')).includes(term) && p.prices.some(v=>v>=low&&v<=high);
    });
    if(order==='created_descending')ids.sort((a,b)=>items[b].date.localeCompare(items[a].date));
    if(order==='price_ascending'||order==='price_descending')
      ids.sort((a,b)=>(items[a].prices[0]-items[b].prices[0])*(order==='price_ascending'?1:-1));
    const count=Math.max(1,Math.ceil(ids.length/12));
    const page=Math.min(count,Math.max(1,parseInt(params.get('page'),10)||1));
    grid.querySelector('.grid-product--wrapper').innerHTML=ids.slice(12*(page-1),12*page).map(id=>items[id].card).join('');
    grid.querySelector('.empty-layout-product')?.remove();
    const links=grid.querySelector('.qt-pages');
    links.replaceChildren();
    if(count>1)for(let n=1;n<=count;n++){
      const a=document.createElement('a');
      const query=new URLSearchParams(params);
      query.set('page',n);
      a.href='?'+query;
      a.textContent=n;
      if(page===n)a.setAttribute('aria-current','page');
      links.append(a);
    }
    const total=document.createElement('span');
    total.textContent=ids.length?ids.length+' sản phẩm':'Không tìm thấy sản phẩm phù hợp';
    links.append(total);
  }
  document.addEventListener('DOMContentLoaded',()=>{
    const grid=document.querySelector('grid-product');
    if(!grid || !window.qtCatalog)return;
    function update(key,val){
      if(val)params.set(key,val);else params.delete(key);
      params.delete('page');
      history.replaceState({},'',location.pathname+(params.size?'?'+params:''));
      draw(grid);
    }
    for(const select of document.querySelectorAll('select.select-wrapper')){
      const caption=()=>{select.parentElement.querySelector('.select--text').textContent=select.selectedOptions[0].textContent.trim()};
      select.value=params.get('sort_by')||'';
      if(select.selectedIndex<0)select.selectedIndex=0;
      caption();
      select.onchange=()=>{caption();update('sort_by',select.value)};
    }
    for(const input of document.querySelectorAll('input[data-input]')){
      const field=input.dataset.input.split('-')[0];
      input.value=params.get(field)||'';
      input.addEventListener('change',()=>update(field,input.value));
      input.addEventListener('keydown',e=>{if(e.key==='Enter')input.blur()});
    }
    draw(grid);
  });
})();
