// Case Xpert: abas dos feature canvases (setas do teclado mudam de aba, como pede o padrão de tablist).
document.querySelectorAll('[data-cx-abas]').forEach((grupo) => {
  const abas = [...grupo.querySelectorAll('[role="tab"]')];
  const ativar = (aba, foco = false) => {
    abas.forEach((a) => {
      const sel = a === aba;
      a.setAttribute('aria-selected', String(sel));
      a.tabIndex = sel ? 0 : -1;
      const painel = document.getElementById(a.getAttribute('aria-controls'));
      if (painel) painel.hidden = !sel;
    });
    if (foco) aba.focus();
  };
  abas.forEach((aba, i) => {
    aba.addEventListener('click', () => ativar(aba));
    aba.addEventListener('keydown', (e) => {
      const n = abas.length;
      const alvo = { ArrowRight: (i + 1) % n, ArrowLeft: (i - 1 + n) % n, Home: 0, End: n - 1 }[e.key];
      if (alvo === undefined) return;
      e.preventDefault();
      ativar(abas[alvo], true);
    });
  });
});

// Landing page ao vivo dentro da moldura: o iframe tem 1440 px de largura e é reduzido para caber.
document.querySelectorAll('[data-cl-ao-vivo]').forEach((caixa) => {
  const largura = Number(caixa.dataset.largura) || 1440;
  const medir = () => caixa.style.setProperty('--s', String(caixa.clientWidth / largura));
  medir();
  if ('ResizeObserver' in window) new ResizeObserver(medir).observe(caixa);
  const quadro = caixa.querySelector('iframe');
  quadro?.addEventListener('load', () => { const foto = caixa.querySelector('img'); if (foto) foto.style.visibility = 'hidden'; });
});

// Vídeos curtos: tocam sem som só enquanto aparecem na tela; um toque liga e desliga o som.
const videos = [...document.querySelectorAll('[data-cl-video]')];
if (videos.length) {
  const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const visto = new IntersectionObserver((entradas) => {
    entradas.forEach(({ target: v, isIntersecting }) => {
      if (isIntersecting && !calmo) { v.preload = 'auto'; v.play().catch(() => {}); }
      else v.pause();
    });
  }, { threshold: 0.35 });
  videos.forEach((v) => {
    visto.observe(v);
    v.parentElement.addEventListener('click', () => {
      const ligar = v.muted;
      videos.forEach((o) => { o.muted = true; o.parentElement.classList.remove('cl-video--som'); });
      v.muted = !ligar;
      if (ligar) { v.parentElement.classList.add('cl-video--som'); v.play().catch(() => {}); }
    });
  });
}

// A história em 4 passos: acende quando entra na tela.
document.querySelectorAll('[data-cx-historia]').forEach((sec) => {
  if (!('IntersectionObserver' in window)) { sec.classList.add('visivel'); return; }
  const io = new IntersectionObserver(([en]) => { if (en.isIntersecting) { sec.classList.add('visivel'); io.disconnect(); } }, { threshold: 0.3 });
  io.observe(sec);
});

// curva da jornada (case do site): a linha se desenha quando entra na tela
document.querySelectorAll('.cs-curva').forEach((svg) => {
  const ver = new IntersectionObserver(([e]) => { if (e.isIntersecting) { svg.classList.add('cs-visto'); ver.disconnect(); } }, { threshold: 0.4 });
  ver.observe(svg);
});
