// Universo de cursos: a pilha de capas se abre com o scroll (seção fixa) e passa a orbitar
// em volta da mensagem central. A órbita acelera do zero com a curva --black-scroll-ease e
// pausa com o mouse em cima de uma capa, com toque, foco de teclado ou modal aberto.
const secao = document.querySelector('.black-course-universe');
if (secao) {
  const semReducao = matchMedia('(prefers-reduced-motion: no-preference)');
  let desmontar;
  const montar = () => {
    desmontar?.();
    desmontar = undefined;
    if (semReducao.matches) desmontar = criarUniverso(secao);
  };
  montar();
  semReducao.addEventListener('change', montar);
}

function criarUniverso(secao) {
  const palco = secao.querySelector('.course-universe-stage');
  const voos = [...secao.querySelectorAll('.course-flight')];
  const mensagem = secao.querySelector('.course-universe-message');
  const convite = secao.querySelector('.course-universe-prompt');
  if (!palco || !voos.length || !mensagem) return undefined;

  // Só a capa do topo da pilha é clicável enquanto a pilha está fechada.
  const capasDeTras = voos
    .filter((v) => Number(v.style.getPropertyValue('--course-stack-rank')) < voos.length - 1)
    .map((v) => v.querySelector('.course-tile'));
  let capasLiberadas = true;
  const liberarCapas = (sim) => {
    if (sim === capasLiberadas) return;
    capasLiberadas = sim;
    capasDeTras.forEach((c) => { if (c) c.disabled = !sim; });
  };

  const mouseFino = matchMedia('(hover: hover) and (pointer: fine)');
  const anelPrimeiro = secao.classList.contains('course-universe-anel-primeiro');
  const celular = matchMedia('(max-width: 767px)');
  secao.dataset.motionReady = '';

  const ROLAGEM = 1000;       // duração fictícia das animações "scrubadas" (currentTime = progresso × 1000)
  const INICIO = 0.05;        // progresso em que a pilha começa a abrir
  const ESPALHA = 0.04;       // atraso extra entre a primeira e a última capa
  const FASES = {
    desktop: { fimAbertura: 0.86, inicioMensagem: 0.18, mensagemPronta: 0.72 },
    anel: { fimAbertura: 0.56, inicioMensagem: 0.6, mensagemPronta: 0.78 },
  };

  let rolagens = [];          // animações controladas pelo scroll (abertura e mensagem)
  let orbitas = [];           // animações infinitas da órbita
  let specs = [];
  let raio = 0, perspectiva = 0, duracaoOrbita = 0, tempoOrbita = 0, fase = 0;
  let orbitando = false, voltouDaOrbita = false;
  let duracaoEntrada = 0, rampa, quadroRampa = 0, rampaFeita = false, velocidade = 0, ease = '';
  let quadroScroll = 0, refazer = true, palcoNaTela = false, fracaoNaTela = 0, ultimo = -1;
  let mouseNaCapa = false, tocando = false, focoTeclado = false, modalAberto = !!document.querySelector('dialog[open]'), vivo = true;
  let anelCelular = false;
  let progresso = 0;
  let { fimAbertura, inicioMensagem, mensagemPronta } = FASES.desktop;
  let aberto = fimAbertura + ESPALHA;
  let limiteVolta = fimAbertura;

  const podeGirar = () => vivo && progresso >= aberto && palcoNaTela && !document.hidden && !modalAberto && !mouseNaCapa && !tocando && !focoTeclado;

  // A rampa é uma animação vazia no palco: o progresso dela (com o easing da página) vira a playbackRate da órbita.
  const acelerar = () => {
    quadroRampa = 0;
    if (!podeGirar() || !rampa) return;
    velocidade = Math.max(0, Math.min(1, rampa.effect?.getComputedTiming().progress ?? 0));
    orbitas.forEach((a) => a.updatePlaybackRate(velocidade));
    if (velocidade >= 1) { rampaFeita = true; rampa.cancel(); rampa = undefined; }
    else quadroRampa = requestAnimationFrame(acelerar);
  };

  const sincronizar = () => {
    if (rampa?.playState === 'finished') {
      velocidade = 1; rampaFeita = true;
      orbitas.forEach((a) => a.updatePlaybackRate(velocidade));
      rampa.cancel(); rampa = undefined;
      cancelAnimationFrame(quadroRampa); quadroRampa = 0;
    }
    const gira = podeGirar() && orbitas.length > 0;
    secao.toggleAttribute('data-courses-running', gira);
    secao.toggleAttribute('data-primary-visible', fracaoNaTela > 0.7 && progresso >= mensagemPronta);
    if (gira && rampa) {
      if (rampa.playState !== 'running') rampa.play();
      quadroRampa ||= requestAnimationFrame(acelerar);
    } else if (!gira) {
      if (rampa && rampa.playState !== 'paused') rampa.pause();
      cancelAnimationFrame(quadroRampa); quadroRampa = 0;
    }
    orbitas.forEach((a) => {
      if (gira && a.playState !== 'running') a.play();
      else if (!gira && a.playState !== 'paused') a.pause();
    });
  };

  // Animação "scrubada": segura `de` até `inicio`, vai até `para` em `fim`, segura até o final.
  const scrub = (el, de, para, inicio, fim, easing = 'linear') => {
    const a = el.animate([
      { ...de, offset: 0 }, { ...de, offset: inicio, easing }, { ...para, offset: fim }, { ...para, offset: 1 },
    ], { duration: ROLAGEM, fill: 'both' });
    a.pause();
    rolagens.push(a);
  };

  const transformOrbita = (s, f = s.fase + fase) => {
    const ang = f * Math.PI * 2 - Math.PI / 2;
    return `translate(-50%, -50%) translate3d(${Math.cos(ang) * raio}px, ${Math.sin(ang) * raio}px, 0) perspective(${perspectiva}px) rotateX(${s.tiltX}deg) rotateY(${s.tiltY}deg) rotateZ(${s.rotacao}deg) scale(${s.escala})`;
  };

  const comecarOrbita = () => {
    if (orbitas.length) return;
    orbitando = true;
    if (!rampaFeita && !rampa) {
      rampa = palco.animate([], { duration: duracaoEntrada, easing: ease, fill: 'both' });
      rampa.pause();
      rampa.currentTime = 0;
    }
    specs.forEach((s) => {
      const quadros = Array.from({ length: 97 }, (_, k) => ({ offset: k / 96, transform: transformOrbita(s, s.fase + fase + k / 96) }));
      const a = s.el.animate(quadros, { duration: duracaoOrbita, iterations: Infinity, easing: 'linear', fill: 'both' });
      a.pause();
      a.playbackRate = velocidade;
      a.currentTime = tempoOrbita;
      orbitas.push(a);
    });
  };

  // Rolou de volta para cima: guarda onde a órbita parou e volta a controlar as capas pelo scroll.
  const pararOrbita = () => {
    const t = Number(orbitas[0]?.currentTime ?? tempoOrbita);
    fase = (fase + t / duracaoOrbita) % 1;
    orbitas.forEach((a) => a.cancel());
    orbitas = [];
    tempoOrbita = 0; orbitando = false;
    rampa?.cancel(); rampa = undefined;
    cancelAnimationFrame(quadroRampa); quadroRampa = 0;
    rampaFeita = false; velocidade = 0; voltouDaOrbita = true; refazer = true;
  };

  // Mede tudo e recria as animações de abertura. Roda no início, no resize e quando volta da órbita.
  const montarAnimacoes = () => {
    tempoOrbita = Number(orbitas[0]?.currentTime ?? tempoOrbita);
    rolagens.forEach((a) => a.cancel());
    orbitas.forEach((a) => a.cancel());
    rolagens = []; orbitas = []; specs = [];

    anelCelular = anelPrimeiro && celular.matches;
    ({ fimAbertura, inicioMensagem, mensagemPronta } = anelCelular ? FASES.anel : FASES.desktop);
    aberto = fimAbertura + ESPALHA;
    limiteVolta = fimAbertura;

    const st = getComputedStyle(palco);
    const num = (p) => parseFloat(st.getPropertyValue(p));
    ease = st.getPropertyValue('--black-scroll-ease').trim() || st.getPropertyValue('--ease-in-out').trim();
    const entrada = st.getPropertyValue('--black-orbit-entry-duration').trim() || st.getPropertyValue('--duration-reveal').trim();
    duracaoEntrada = parseFloat(entrada) * (entrada.endsWith('ms') ? 1 : 1000);
    rampa?.effect?.updateTiming({ duration: duracaoEntrada, easing: ease });

    const pilhaX = num('--black-courses-stack-x');
    const pilhaY = num('--black-courses-stack-y');
    const folga = num('--black-courses-orbit-clearance');
    const giro = num('--black-courses-spread-turn');
    const giroPasso = num('--black-courses-spread-turn-step');
    const tiltX = num('--black-courses-tilt-x');
    const tiltY = num('--black-courses-tilt-y');
    const escala = num('--black-courses-spread-scale');
    const escalaPasso = num('--black-courses-spread-step');
    const escalaMax = escala + 3 * escalaPasso;
    const largura = voos[0].offsetWidth;
    const altura = voos[0].offsetHeight;
    perspectiva = num('--black-courses-perspective');
    duracaoOrbita = num('--black-courses-orbit-duration') * 1000;

    // Meia-caixa da capa mais inclinada e maior, com a ampliação da perspectiva.
    const rad = Math.PI / 180;
    const giroMax = (giro + 2 * giroPasso) * rad;
    const profundidade = (largura * Math.sin(tiltY * rad) + altura * Math.sin(tiltX * rad)) / 2;
    const ampliacao = perspectiva / (perspectiva - profundidade);
    const MARGEM = 1.025;
    const meiaL = ((largura * Math.cos(giroMax) + altura * Math.sin(giroMax)) / 2) * escalaMax * ampliacao * MARGEM;
    const meiaA = ((largura * Math.sin(giroMax) + altura * Math.cos(giroMax)) / 2) * escalaMax * ampliacao * MARGEM;

    // O raio é o menor que deixa as capas longe de cada linha de texto e do botão da mensagem.
    const caixaMsg = mensagem.getBoundingClientRect();
    const cx = caixaMsg.left + caixaMsg.width / 2;
    const cy = caixaMsg.top + caixaMsg.height / 2;
    const linhas = [];
    mensagem.querySelectorAll('h2, p').forEach((el) => {
      const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
      while (w.nextNode()) {
        if (!w.currentNode.textContent.trim()) continue;
        const r = document.createRange();
        r.selectNodeContents(w.currentNode);
        linhas.push(...r.getClientRects());
      }
    });
    const cta = mensagem.querySelector('.course-universe-cta');
    if (cta) linhas.push(cta.getBoundingClientRect());
    if (!linhas.length) linhas.push(caixaMsg);
    raio = Math.max(...linhas.map((r) => Math.hypot(
      Math.max(Math.abs(r.left - cx), Math.abs(r.right - cx)) + meiaL + folga,
      Math.max(Math.abs(r.top - cy), Math.abs(r.bottom - cy)) + meiaA + folga,
    )));
    if (anelCelular) secao.style.setProperty('--black-courses-anel-palco', `${Math.ceil(2 * (raio + meiaA + folga))}px`);
    else if (anelPrimeiro) secao.style.removeProperty('--black-courses-anel-palco');

    const giroPilha = num('--black-courses-stack-turn');
    const escalaPilha = num('--black-courses-stack-scale');
    voos.forEach((el, i) => {
      const pos = parseFloat(el.style.getPropertyValue('--course-stack-rank')) - (voos.length - 1) / 2;
      const s = {
        el,
        fase: i / voos.length,
        rotacao: (i % 2 ? 1 : -1) * (giro + (i % 3) * giroPasso),
        tiltX: (i % 2 ? -1 : 1) * tiltX,
        tiltY: ((i % 3) - 1) * tiltY,
        escala: escala + (i % 4) * escalaPasso,
      };
      specs.push(s);
      const atraso = (i / Math.max(1, voos.length - 1)) * ESPALHA;
      const naPilha = `translate(-50%, -50%) translate3d(${pos * pilhaX}px, ${pos * pilhaY}px, 0) rotateY(${giroPilha}deg) rotate(-4deg) scale(${escalaPilha})`;
      scrub(el, { transform: naPilha }, { transform: transformOrbita(s) }, INICIO + atraso, fimAbertura + atraso, ease);
    });
    scrub(mensagem, { opacity: 0, transform: 'translate(-50%, -45%)' }, { opacity: 1, transform: 'translate(-50%, -50%)' },
      inicioMensagem, mensagemPronta, st.getPropertyValue('--ease-out-soft').trim());
    if (convite) scrub(convite, { opacity: 1 }, { opacity: 0 }, 0.08, 0.35);
    refazer = false;
    ultimo = -1;
  };

  const aoRolar = () => {
    quadroScroll = 0;
    if (refazer) montarAnimacoes();
    const percurso = secao.offsetHeight - palco.offsetHeight;
    const andado = anelCelular
      ? palco.getBoundingClientRect().top - secao.getBoundingClientRect().top
      : -secao.getBoundingClientRect().top;
    const a = focoTeclado ? 1 : percurso > 0 ? Math.max(0, Math.min(1, andado / percurso)) : 1;
    if (orbitando && a < limiteVolta) pararOrbita();
    if (a <= INICIO / 2 && voltouDaOrbita) { fase = 0; voltouDaOrbita = false; refazer = true; }
    if (refazer) montarAnimacoes();
    // Depois de orbitar, o leque fica aberto até rolar de volta; ao voltar, fecha proporcionalmente.
    progresso = orbitando ? Math.max(aberto, a) : voltouDaOrbita && a < aberto ? Math.min(aberto, (aberto / limiteVolta) * a) : a;
    if (progresso !== ultimo) { rolagens.forEach((x) => { x.currentTime = progresso * ROLAGEM; }); ultimo = progresso; }
    secao.toggleAttribute('data-message-ready', progresso >= mensagemPronta);
    secao.toggleAttribute('data-courses-open', progresso >= aberto);
    liberarCapas(progresso >= aberto);
    if (orbitando || a >= aberto) comecarOrbita();
    sincronizar();
  };
  const pedir = () => { quadroScroll ||= requestAnimationFrame(aoRolar); };
  const aoScroll = () => { if (palcoNaTela && !document.hidden && !modalAberto) pedir(); };
  const aoRedimensionar = () => { refazer = true; pedir(); };
  const aoMudarVisibilidade = () => { if (document.hidden) tocando = false; sincronizar(); if (!document.hidden) pedir(); };

  const ioPalco = new IntersectionObserver((es) => {
    palcoNaTela = es[0].isIntersecting;
    fracaoNaTela = es[0].intersectionRatio;
    sincronizar();
    if (palcoNaTela) pedir();
  }, { threshold: [0, 0.25, 0.7, 1] });
  ioPalco.observe(palco);
  const ro = new ResizeObserver(aoRedimensionar);
  ro.observe(palco);
  ro.observe(mensagem);
  const mo = new MutationObserver(() => {
    modalAberto = !!document.querySelector('dialog[open]');
    sincronizar();
    if (!modalAberto) pedir();
  });
  mo.observe(document.body, { subtree: true, attributes: true, attributeFilter: ['open'] });

  const sobreCapa = (e) => {
    if (mouseFino.matches && e.target instanceof Element && e.target.closest('.course-tile')) { mouseNaCapa = true; sincronizar(); }
  };
  const saiuDaCapa = (e) => {
    if (!(e.target instanceof Element) || !e.target.closest('.course-tile')) return;
    mouseNaCapa = mouseFino.matches && e.relatedTarget instanceof Element && secao.contains(e.relatedTarget) && !!e.relatedTarget.closest('.course-tile');
    sincronizar();
  };
  const tocouCapa = (e) => {
    if (e.pointerType !== 'touch' || !(e.target instanceof Element) || !e.target.closest('.course-tile')) return;
    tocando = true; sincronizar();
  };
  const soltou = () => { if (tocando) { tocando = false; sincronizar(); } };
  const focou = (e) => {
    focoTeclado = e.target instanceof Element && e.target.matches(':focus-visible') && !!e.target.closest('.course-flight, .course-universe-message');
    if (focoTeclado) { progresso = 1; aoRolar(); } else sincronizar();
  };
  const desfocou = () => queueMicrotask(() => {
    if (!vivo) return;
    focoTeclado = !!secao.querySelector('.course-tile:focus-visible, .course-universe-cta:focus-visible');
    sincronizar();
  });

  secao.addEventListener('pointerover', sobreCapa);
  secao.addEventListener('pointerout', saiuDaCapa);
  secao.addEventListener('pointerdown', tocouCapa, { passive: true });
  addEventListener('pointerup', soltou, { passive: true });
  addEventListener('pointercancel', soltou, { passive: true });
  secao.addEventListener('focusin', focou);
  secao.addEventListener('focusout', desfocou);
  addEventListener('scroll', aoScroll, { passive: true });
  addEventListener('resize', aoRedimensionar, { passive: true });
  addEventListener('pageshow', aoRedimensionar);
  document.addEventListener('visibilitychange', aoMudarVisibilidade);
  document.fonts.ready.then(() => { if (vivo) aoRedimensionar(); });
  aoRolar();

  return () => {
    vivo = false;
    cancelAnimationFrame(quadroScroll); cancelAnimationFrame(quadroRampa);
    rampa?.cancel();
    ioPalco.disconnect(); ro.disconnect(); mo.disconnect();
    liberarCapas(true);
    rolagens.forEach((a) => a.cancel());
    orbitas.forEach((a) => a.cancel());
    secao.removeEventListener('pointerover', sobreCapa);
    secao.removeEventListener('pointerout', saiuDaCapa);
    secao.removeEventListener('pointerdown', tocouCapa);
    removeEventListener('pointerup', soltou);
    removeEventListener('pointercancel', soltou);
    secao.removeEventListener('focusin', focou);
    secao.removeEventListener('focusout', desfocou);
    removeEventListener('scroll', aoScroll);
    removeEventListener('resize', aoRedimensionar);
    removeEventListener('pageshow', aoRedimensionar);
    document.removeEventListener('visibilitychange', aoMudarVisibilidade);
    if (anelPrimeiro) secao.style.removeProperty('--black-courses-anel-palco');
    ['motionReady', 'messageReady', 'coursesOpen', 'coursesRunning', 'primaryVisible'].forEach((k) => delete secao.dataset[k]);
  };
}
