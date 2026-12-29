// 언어 메뉴는 바깥을 누르거나 Esc를 누르면 닫는다
const lang = document.querySelector('.lang');
addEventListener('click', (e) => lang.contains(e.target) || lang.removeAttribute('open'));
addEventListener('keydown', (e) => e.key === 'Escape' && lang.removeAttribute('open'));

// "동작 줄이기"가 켜져 있으면 아래는 하지 않는다. 장면이 다 그려진 모습으로 차례로 놓인다
if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const root = document.documentElement;
  const main = document.querySelector('main');
  const scenes = [...document.querySelectorAll('.scene')];
  const dots = [...document.querySelectorAll('.dots i')];
  let queued = false;

  // 장면마다 진행도 --p(0–1)와 단계 data-step을 넣고, 지금 장면의 색으로 본문 바탕을 물들인다
  const update = () => {
    queued = false;
    const vh = innerHeight;
    let now = -1;
    scenes.forEach((s, i) => {
      const r = s.getBoundingClientRect();
      const p = r.height > vh + 1 ? Math.min(1, Math.max(0, -r.top / (r.height - vh))) : r.top < vh * 0.5 ? 1 : 0;
      s.style.setProperty('--p', p.toFixed(4));
      if (s.dataset.steps) s.dataset.step = Math.min(s.dataset.steps - 1, Math.floor(p * s.dataset.steps));
      if (r.top < vh * 0.55) now = i;
      if (r.top < vh * 0.55 && r.bottom > vh * 0.3) s.classList.add('on');
    });
    // 맺음 글자: 화면에 들어오면 물들고, 화면 밖으로 나가면 되돌려 다시 볼 때 또 물든다
    const end = scenes.at(-1);
    const top = end.getBoundingClientRect().top;
    if (top < vh * 0.4) end.classList.add('soak');
    else if (top > vh) end.classList.remove('soak');
    // 0번(첫 화면)과 맺음은 점이 없다
    dots.forEach((d, i) => d.classList.toggle('on', i < now));
    root.classList.toggle('last', now === scenes.length - 1);
    const scene = scenes[Math.max(1, now)];
    main.style.setProperty('--now', scene.style.getPropertyValue('--c'));
    // 맺음만 색을 섞지 않고 흰 바탕 그대로(--tint: 100%)
    main.style.setProperty('--tint', scene.style.getPropertyValue('--tint'));
  };
  root.classList.add('motion');

  // 다짐 장면의 원이 커지기 시작하는 자리('점점' 낱말의 가운데)
  const spot = document.querySelector('.spot');
  const place = () => {
    const pin = spot.closest('.pin');
    const a = spot.getBoundingClientRect();
    const b = pin.getBoundingClientRect();
    pin.style.setProperty('--x', `${a.left - b.left + a.width / 2}px`);
    pin.style.setProperty('--y', `${a.top - b.top + a.height / 2}px`);
  };
  place();
  document.fonts.ready.then(place);
  addEventListener('resize', place);

  addEventListener('scroll', () => queued || ((queued = true), requestAnimationFrame(update)), { passive: true });
  addEventListener('resize', update);
  update();

  // 첫 화면의 빈 점 위를 지나가거나 누르면 그 칸이 물들었다 사라진다
  const pin = document.querySelector('.hero .pin');
  const heart = document.querySelector('.heart');
  const colors = dots.map((d) => d.style.getPropertyValue('--c'));
  let last = '';
  let n = 0;
  const paint = (e) => {
    const h = heart.getBoundingClientRect();
    const b = pin.getBoundingClientRect();
    const P = h.width / 11;
    const x = Math.floor((e.clientX - h.left) / P);
    const y = Math.floor((e.clientY - h.top) / P);
    if (`${x},${y}` === last) return;
    last = `${x},${y}`;
    const dot = document.createElement('i');
    dot.className = 'splash';
    dot.style.cssText = `left:${h.left - b.left + (x + 0.5) * P}px;top:${h.top - b.top + (y + 0.5) * P}px;background:${colors[n++ % colors.length]}`;
    dot.addEventListener('animationend', () => dot.remove());
    pin.prepend(dot);
  };
  pin.addEventListener('pointermove', paint);
  pin.addEventListener('pointerdown', paint);
}
