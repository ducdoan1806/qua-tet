(() => {
  const root = document.querySelector('.gift-showcase');
  if (!root) return;
  const slides = [...root.querySelectorAll('.gift-slide')];
  const dots = [...root.querySelectorAll('[data-gift-index]')];
  let current = 0;
  function show(index) {
    current = (index + slides.length) % slides.length;
    slides.forEach((slide,i) => {
      slide.hidden = i !== current;
      dots[i].setAttribute('aria-pressed', String(i === current));
    });
  }
  dots.forEach((button,i) => button.addEventListener('click', () => show(i)));
  root.querySelectorAll('[data-gift-step]').forEach(button => {
    button.addEventListener('click', () => show(current + Number(button.dataset.giftStep)));
  });
  root.addEventListener('keydown', event => {
    if (!['ArrowLeft','ArrowRight'].includes(event.key)) return;
    event.preventDefault();
    const focus = event.target;
    show(current + (event.key === 'ArrowRight' ? 1 : -1));
    if (focus.closest('.gift-dots')) dots[current].focus({preventScroll:true});
    if (focus.closest('.gift-slide')) {
      const selector = focus.matches('.gift-photo') ? '.gift-photo' : '.gift-offer a';
      slides[current].querySelector(selector).focus({preventScroll:true});
    }
  });
  let start;
  root.addEventListener('touchstart', e => {
    start = e.touches.length === 1 ? e.touches[0] : null;
  }, {passive:true});
  root.addEventListener('touchcancel', () => { start = null; });
  root.addEventListener('touchend', e => {
    if (!start) return;
    const dx = e.changedTouches[0].clientX - start.clientX;
    const dy = e.changedTouches[0].clientY - start.clientY;
    start = null;
    if (Math.abs(dx) > 48 && Math.abs(dx) > Math.abs(dy)*1.5) show(current + (dx < 0 ? 1 : -1));
  }, {passive:true});
})();
