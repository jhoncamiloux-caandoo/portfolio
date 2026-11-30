// "Frentes de atuação": roda de cartões. O do meio fica em destaque; os vizinhos encolhem, esmaecem e
// desfocam (mesmos valores do portfólio da Vercel). A cada 1,6 s o próximo sobe para o centro.
const roda = document.querySelector('[data-cr-roda]');
if (roda) {
  const itens = [...roda.querySelectorAll('.cr-roda-item')];
  const n = itens.length;
  // distância do centro → [deslocamento em px, escala, opacidade, desfoque em px]
  const POS = [[0, 1, 1, 0], [74, 0.94, 0.75, 0], [138, 0.88, 0.4, 2], [194, 0.82, 0.15, 5]];
  const reduz = matchMedia('(prefers-reduced-motion: reduce)');
  let atual = 0, relogio = 0, naTela = false;

  const desenhar = () => {
    const fator = roda.offsetHeight < 420 ? 0.82 : 1; // celular: roda mais baixa
    itens.forEach((el, i) => {
      let d = (i - atual) % n;
      if (d > n / 2) d -= n;
      if (d < -n / 2) d += n;
      const a = Math.abs(d), s = Math.sign(d);
      const [y, esc, op, blur] = a < POS.length ? POS[a] : [250, 0.78, 0, 6];
      el.style.transform = `translateY(calc(-50% + ${s * y * fator}px)) scale(${esc})`;
      el.style.opacity = op;
      el.style.filter = blur ? `blur(${blur}px)` : 'none';
      el.style.zIndex = String(10 - a);
      el.classList.toggle('ativo', d === 0);
    });
  };
  const passo = () => { atual = (atual + 1) % n; desenhar(); };
  const sincronizar = () => {
    const pode = naTela && !document.hidden && !reduz.matches;
    if (pode && !relogio) relogio = setInterval(passo, 1600);
    if (!pode && relogio) { clearInterval(relogio); relogio = 0; }
  };
  new IntersectionObserver(([e]) => { naTela = e.isIntersecting; sincronizar(); }).observe(roda);
  document.addEventListener('visibilitychange', sincronizar);
  reduz.addEventListener('change', sincronizar);
  addEventListener('resize', desenhar);
  desenhar();
}
