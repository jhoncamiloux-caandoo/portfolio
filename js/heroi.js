// Banner "gr◐wth": o toggle liga sozinho logo depois de carregar e a versão clara do banner se abre num
// círculo que nasce da bolinha. Depois disso ele troca (desliga, liga…) a cada 30 s.
//   1,3 s: liga (troca de 0,7 s) · +30 s: desliga · +30 s: liga · …
// O cursor "clica" 0,35 s antes de cada troca. Clicar no toggle troca na hora e para o automático.

const heroi = document.querySelector('[data-cr-heroi]');
const claro = heroi?.querySelector('[data-cr-claro]');
const toggle = heroi?.querySelector('[data-cr-toggle]');

if (heroi && claro && toggle) {
  const reduz = matchMedia('(prefers-reduced-motion: reduce)');
  const PRIMEIRA = 1.3, INTERVALO = 30, TROCA = 0.7, CLIQUE = 0.35;
  const io = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
  const cursores = [...heroi.querySelectorAll('.cr-cursor svg')];

  let medida = null;
  const medir = () => {
    const h = heroi.getBoundingClientRect();
    const t = toggle.getBoundingClientRect();
    // Centro da bolinha desligada (meia altura a partir da esquerda) e quanto ela anda até ligar.
    const x0 = t.left - h.left + t.height / 2;
    const y = t.top - h.top + t.height / 2;
    const curso = t.width - t.height;
    const longe = (x) => Math.hypot(Math.max(x, h.width - x), Math.max(y, h.height - y));
    medida = { x0, y, curso, raio: Math.max(longe(x0), longe(x0 + curso)) + 4 };
  };

  // k: 0 desligado → 1 ligado. sq: achata a bolinha no meio do caminho. cl: aperto do cursor.
  const desenhar = (k, sq = 1, cl = 1) => {
    if (!medida) medir();
    heroi.style.setProperty('--k', k.toFixed(4));
    heroi.style.setProperty('--sq', sq.toFixed(4));
    cursores.forEach((c) => c.style.setProperty('--cl', cl.toFixed(4)));
    const cx = medida.x0 + medida.curso * k;
    const r = k <= 0 ? 0 : k >= 1 ? medida.raio : medida.raio * k;
    claro.style.clipPath = `circle(${r.toFixed(1)}px at ${cx.toFixed(1)}px ${medida.y.toFixed(1)}px)`;
    heroi.dataset.ligado = String(k >= 0.5);
  };

  const quadro = (t) => {
    let k, mov = -1, proxima;
    if (t < PRIMEIRA) { k = 0; proxima = PRIMEIRA; }
    else {
      const n = Math.floor((t - PRIMEIRA) / INTERVALO);   // quantas trocas já começaram
      const u = t - PRIMEIRA - n * INTERVALO;              // tempo desde a última troca
      const alvo = n % 2 === 0 ? 1 : 0;
      if (u < TROCA) { mov = u / TROCA; k = alvo ? io(mov) : 1 - io(mov); } else k = alvo;
      proxima = PRIMEIRA + (n + 1) * INTERVALO;
    }
    const sq = mov >= 0 ? 1 + 0.16 * Math.sin(Math.PI * mov) : 1;
    let cl = 1;
    const c = (t - (proxima - CLIQUE)) / CLIQUE;
    if (c >= 0 && c <= 1) cl = 1 - 0.16 * Math.sin(Math.PI * c);
    desenhar(k, sq, cl);
  };

  // ------------------------------------------------ automático
  let relogio = 0, ultimo = 0, quadroId = 0, naTela = true, manual = false;
  const rodar = (agora) => {
    if (ultimo) relogio += Math.min(0.1, (agora - ultimo) / 1000);
    ultimo = agora;
    quadro(relogio);
    quadroId = requestAnimationFrame(rodar);
  };
  const sincronizar = () => {
    const pode = naTela && !document.hidden && !reduz.matches && !manual;
    if (pode && !quadroId) { ultimo = 0; quadroId = requestAnimationFrame(rodar); }
    if (!pode && quadroId) { cancelAnimationFrame(quadroId); quadroId = 0; }
  };

  // ------------------------------------------------ clique: troca na hora e assume o controle
  let ligado = false, anim = 0;
  const trocar = () => {
    manual = true;
    sincronizar();
    const k0 = parseFloat(heroi.style.getPropertyValue('--k')) || 0;
    ligado = k0 < 0.5;
    const alvo = ligado ? 1 : 0;
    cancelAnimationFrame(anim);
    if (reduz.matches) { desenhar(alvo); return; }
    const inicio = performance.now();
    const passo = (agora) => {
      const u = Math.min(1, (agora - inicio) / (TROCA * 1000));
      desenhar(k0 + (alvo - k0) * io(u), 1 + 0.16 * Math.sin(Math.PI * u));
      if (u < 1) anim = requestAnimationFrame(passo);
    };
    anim = requestAnimationFrame(passo);
  };
  toggle.addEventListener('click', trocar);

  // Pills: foco seletivo. O mouse só chega na camada escura (a clara não recebe eventos), então a pill em foco
  // vai para data-chip-foco no banner e o CSS destaca a mesma pill nas duas camadas.
  heroi.querySelectorAll('.cr-camada--escuro .cr-chip').forEach((chip, i) => {
    chip.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') heroi.dataset.chipFoco = String(i + 1); });
    chip.addEventListener('pointerleave', () => { delete heroi.dataset.chipFoco; });
  });

  // ------------------------------------------------ medidas e visibilidade
  let espera;
  const remedir = () => {
    clearTimeout(espera);
    espera = setTimeout(() => {
      medir();
      desenhar(parseFloat(heroi.style.getPropertyValue('--k')) || 0);
    }, 120);
  };
  addEventListener('resize', remedir);
  document.fonts?.ready.then(remedir);
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([e]) => { naTela = e.isIntersecting; sincronizar(); }).observe(heroi);
  }
  document.addEventListener('visibilitychange', sincronizar);
  reduz.addEventListener('change', sincronizar);

  medir();
  desenhar(0);
  sincronizar();
}
