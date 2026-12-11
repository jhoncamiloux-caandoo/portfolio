// Interações e animações da LP. Cada bloco é independente e só roda se a seção existir.
const reduzMovimento = matchMedia('(prefers-reduced-motion: reduce)');
const celular = matchMedia('(max-width: 639px)');
const temIO = 'IntersectionObserver' in window;
const raiz = document.documentElement;
const corpo = document.body;
const css = (el, prop) => getComputedStyle(el).getPropertyValue(prop).trim();
const ms = (valor) => parseFloat(valor) * (String(valor).trim().endsWith('ms') ? 1 : 1000);
const remPx = () => parseFloat(getComputedStyle(raiz).fontSize) || 16;
const algumModalAberto = () => !!document.querySelector('dialog[open]');
const naoFalha = () => {};

// Chama fn no máximo uma vez por frame.
function porFrame(fn) {
  let id = 0;
  return () => { id ||= requestAnimationFrame(() => { id = 0; fn(); }); };
}

// Observa a abertura/fechamento de qualquer <dialog>.
function aoMudarModal(fn) {
  new MutationObserver(fn).observe(corpo, { subtree: true, attributes: true, attributeFilter: ['open'] });
}

/* ---------------------------------------------------------------- contato */
// E-mail, LinkedIn, CV e portfólio anterior vêm de js/config.js; links sem destino ficam escondidos.
(function contato() {
  const cfg = window.LP_CONFIG || {};
  const destinos = {
    email: cfg.email ? `mailto:${cfg.email}` : '',
    agenda: cfg.agenda || '',
    'email-texto': cfg.email ? `mailto:${cfg.email}` : '',
    linkedin: cfg.linkedin || '',
    behance: cfg.behance || '',
    medium: cfg.medium || '',
    cv: cfg.cv || '',
    portfolio: cfg.portfolioAnterior || '',
  };
  document.querySelectorAll('[data-contato]').forEach((a) => {
    const tipo = a.dataset.contato;
    const destino = destinos[tipo];
    if (!destino) { if (!['email', 'email-texto', 'agenda'].includes(tipo)) a.hidden = true; return; }
    a.href = destino;
    a.hidden = false;
    if (tipo === 'email-texto') a.textContent = cfg.email;
    if (/^https?:/.test(destino)) { a.target = '_blank'; a.rel = 'noopener'; }
    if (tipo === 'cv' && !/^https?:/.test(destino)) a.setAttribute('download', '');
  });
})();

/* ---------------------------------------------------------------- formações (acordeão em vídeo) */
// Desktop: abre ao passar o mouse e avança sozinho a cada 6 s enquanto a seção está na tela (tempo de ler o resumo do case).
// Celular: toque abre/fecha cada uma.
(function formacoes() {
  const lista = document.querySelector('[data-ins-formacoes]');
  if (!lista) return;
  const itens = [...lista.children];
  const videos = itens.map((i) => i.querySelector('[data-ins-form-video]'));
  const naTela = new Set();
  let atual = itens.find((i) => i.hasAttribute('data-ativa')) ?? itens[0];
  let secaoNaTela = false, mouseDentro = false, escolhidaPeloUsuario = false, perto = false, relogio;

  const tocarVideos = () => videos.forEach((v, i) => {
    if (!v) return;
    const item = itens[i];
    const pode = !celular.matches || (item.hasAttribute('data-ativa') && naTela.has(item));
    if (perto && !reduzMovimento.matches && pode) v.play().catch(naoFalha); else v.pause();
  });
  const abrir = (item) => { atual = item; itens.forEach((i) => i.toggleAttribute('data-ativa', i === item)); tocarVideos(); };
  const alternar = (item) => { const abre = !item.hasAttribute('data-ativa'); item.toggleAttribute('data-ativa', abre); if (abre) atual = item; tocarVideos(); };
  const proxima = () => { const i = itens.findIndex((x) => x.hasAttribute('data-ativa')); abrir(itens[(i + 1) % itens.length]); };
  const agendar = () => {
    clearInterval(relogio); relogio = undefined;
    if (!escolhidaPeloUsuario && secaoNaTela && !mouseDentro && !reduzMovimento.matches && !celular.matches && !document.hidden) relogio = setInterval(proxima, 6000);
  };
  const escolher = (item) => { escolhidaPeloUsuario = true; agendar(); abrir(item); };

  if (temIO) {
    new IntersectionObserver(([e]) => { secaoNaTela = e.isIntersecting; agendar(); }, { threshold: 0.35 }).observe(lista);
    new IntersectionObserver(([e]) => {
      perto = e.isIntersecting;
      if (perto) videos.forEach((v) => v && (v.preload = 'auto'));
      tocarVideos();
    }, { rootMargin: '100% 0px' }).observe(lista);
    const io = new IntersectionObserver((es) => { es.forEach((e) => (e.isIntersecting ? naTela.add(e.target) : naTela.delete(e.target))); tocarVideos(); });
    itens.forEach((i) => io.observe(i));
  } else itens.forEach((i) => naTela.add(i));

  celular.addEventListener('change', () => { if (!celular.matches) abrir(atual); tocarVideos(); agendar(); });
  document.addEventListener('visibilitychange', agendar);
  lista.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') { mouseDentro = true; agendar(); } });
  lista.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse') { mouseDentro = false; agendar(); } });
  itens.forEach((item) => {
    item.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse' && !celular.matches) abrir(item); });
    item.addEventListener('click', (e) => {
      if (!celular.matches) return escolher(item);
      if (e.target.closest('.ins-form-video') && item.hasAttribute('data-ativa')) return;
      alternar(item);
    });
    item.addEventListener('focus', () => { if (!celular.matches) escolher(item); });
    item.addEventListener('keydown', (e) => {
      if (!celular.matches || (e.key !== 'Enter' && e.key !== ' ')) return;
      e.preventDefault(); alternar(item);
    });
  });
})();

/* ---------------------------------------------------------------- manifesto e rodapé: só animam na tela */
function animaSoNaTela(seletor, aplicar) {
  const el = document.querySelector(seletor);
  if (!el || !temIO) return;
  let naTela = false;
  const atualizar = () => aplicar(el, naTela && !document.hidden && !reduzMovimento.matches && !algumModalAberto());
  new IntersectionObserver(([e]) => { naTela = e.isIntersecting; atualizar(); }).observe(el);
  document.addEventListener('visibilitychange', atualizar);
  reduzMovimento.addEventListener('change', atualizar);
  aoMudarModal(atualizar);
}
animaSoNaTela('.ins-manifesto', (el, vivo) => { el.dataset.vivo = String(vivo); });
animaSoNaTela('.black-horizon-footer', (el, tocando) => {
  el.dataset.footerPlaying = String(tocando);
  if (tocando) el.dataset.encontroAmanhecer = '';
});

/* ---------------------------------------------------------------- resultados: o número entra (era o trio da masterclass) */
(function trioMasterclass() {
  const foto = document.querySelector('[data-ins-trio]');
  const marco = document.querySelector('[data-ins-trio-marco]');
  const ceu = foto?.closest('.ins-ceu');
  if (!foto || !marco || !ceu || !temIO || reduzMovimento.matches) return;
  if (marco.getBoundingClientRect().top <= innerHeight) return; // já visível no carregamento
  ceu.dataset.insTrio = 'espera';
  const io = new IntersectionObserver(([e]) => {
    if (!e.isIntersecting) return;
    io.disconnect();
    const pronta = typeof foto.decode !== 'function' || foto.complete ? Promise.resolve() : foto.decode();
    Promise.race([pronta, new Promise((r) => setTimeout(r, 900))]).catch(naoFalha)
      .finally(() => requestAnimationFrame(() => { ceu.dataset.insTrio = 'entra'; }));
  }, { rootMargin: '0px 0px -30% 0px' });
  io.observe(marco);
})();

/* ---------------------------------------------------------------- modais */
// [data-abre-modal="id"] abre, [data-fecha-modal] fecha, clique no fundo fecha.
// data-conteudo-externo="id" move esse elemento para dentro do modal enquanto ele está aberto.
function abrirModal(dialog) {
  if (dialog.open) return;
  const foco = document.activeElement;
  const externo = dialog.dataset.conteudoExterno ? document.getElementById(dialog.dataset.conteudoExterno) : null;
  const destino = dialog.querySelector('[data-conteudo-modal]');
  const pai = externo?.parentNode;
  if (externo && destino && pai) {
    const marca = document.createComment('origem do conteúdo');
    pai.insertBefore(marca, externo);
    destino.appendChild(externo);
    dialog.addEventListener('close', () => { marca.replaceWith(externo); foco?.focus({ preventScroll: true }); }, { once: true });
  }
  dialog.showModal();
  dialog.dispatchEvent(new Event('human:modal-aberta'));
}
document.addEventListener('human:abrir-modal', (e) => {
  const d = document.getElementById(e.detail);
  if (d instanceof HTMLDialogElement) abrirModal(d);
});
document.addEventListener('click', (e) => {
  const alvo = e.target;
  const abre = alvo.closest('[data-abre-modal]');
  if (abre) {
    const d = document.getElementById(abre.dataset.abreModal);
    if (d instanceof HTMLDialogElement) {
      e.preventDefault();
      if (abre.hasAttribute('data-fecha-modal')) abre.closest('dialog')?.close();
      abrirModal(d);
    }
    return;
  }
  if (alvo.closest('[data-fecha-modal]')) { alvo.closest('dialog')?.close(); return; }
  if (alvo instanceof HTMLDialogElement) alvo.close();
});

/* ---------------------------------------------------------------- como eu trabalho (era o ecossistema Human) */
// A tela à esquerda fica fixa e mostra a frente (Studio, Academy…) que passa pelo meio da viewport.
(function ecossistema() {
  const video = document.querySelector('[data-ins-eco-video]');
  if (video && temIO) {
    let naTela = false;
    const sincronizar = () => (naTela && !reduzMovimento.matches ? video.play().catch(naoFalha) : video.pause());
    const carregar = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting || reduzMovimento.matches) return;
      carregar.disconnect(); video.preload = 'auto'; video.load(); sincronizar();
    }, { rootMargin: '100% 0px' });
    carregar.observe(video);
    new IntersectionObserver(([e]) => { naTela = e.isIntersecting; sincronizar(); }).observe(video);
    reduzMovimento.addEventListener('change', sincronizar);
  }

  const palco = document.querySelector('[data-ins-eco-palco]');
  if (!palco) return;
  const frentes = [...palco.querySelectorAll('[data-ins-eco-frente]')];
  const marcas = [...palco.querySelectorAll('[data-ins-eco-marca]')];
  const tela = palco.querySelector('.ins-eco-tela');
  const num = palco.querySelector('[data-ins-eco-num]');
  const nomeAtual = palco.querySelector('[data-ins-eco-nome]');
  const passo = palco.querySelector('[data-cr-eco-passo]');
  const titulo = palco.querySelector('[data-cr-eco-titulo]');
  const barra = palco.querySelector('[data-cr-eco-barra]');
  if (barra) barra.style.transform = `scaleX(${1 / frentes.length})`;
  const secao = palco.closest('.ins-eco');
  const ateTablet = matchMedia('(max-width: 1023px)');
  let ativa = 0, linha = 0;

  const ativar = (i) => {
    if (i === ativa) return;
    ativa = i;
    frentes.forEach((f, k) => f.toggleAttribute('data-ativa', k === i));
    marcas.forEach((m, k) => m.classList.toggle('ativa', k === i));
    if (num) num.textContent = String(i + 1).padStart(2, '0');
    if (nomeAtual) nomeAtual.textContent = frentes[i]?.querySelector('.ins-eco-nome')?.textContent ?? '';
    // Painel à esquerda: número do passo, título e barra de progresso.
    if (passo) passo.textContent = String(i + 1).padStart(2, '0');
    if (titulo) titulo.textContent = frentes[i]?.dataset.titulo ?? '';
    if (barra) barra.style.transform = `scaleX(${(i + 1) / frentes.length})`;
  };
  const conferir = () => {
    let i = 0;
    for (let k = 1; k < frentes.length && frentes[k].getBoundingClientRect().top <= linha; k++) i = k;
    ativar(i);
  };
  // Linha de corte: meio da tela no desktop; no celular, logo abaixo da tela fixa.
  const medir = () => {
    const ultima = frentes[frentes.length - 1];
    if (secao && ultima) secao.style.setProperty('--eco-cauda', `${ultima.offsetHeight + 12}px`);
    const h = innerHeight;
    if (!ateTablet.matches || !tela || getComputedStyle(tela).position !== 'sticky') { linha = h / 2; return; }
    const rem = remPx();
    const alturaTela = tela.offsetHeight;
    const maiorFrente = Math.max(...frentes.map((f) => f.offsetHeight));
    const baixo = h - 4.5 * rem - maiorFrente + rem;
    linha = Math.min(alturaTela + 9.5 * rem, (alturaTela + maiorFrente + baixo) / 2);
  };
  const tudo = () => { medir(); conferir(); };
  addEventListener('scroll', porFrame(conferir), { passive: true });
  tudo();
  ateTablet.addEventListener('change', tudo);
  let espera;
  addEventListener('resize', () => { clearTimeout(espera); espera = setTimeout(tudo, 150); });
})();

/* ---------------------------------------------------------------- barra fixa de contato */
// Aparece (sobe 0,5 rem com fade de 200 ms) quando o banner sai da tela; some com modal aberto.
(function barraDeCompra() {
  const barra = document.querySelector('.ins-barra');
  if (!barra) return;
  const ease = css(corpo, '--ease-out-strong') || 'ease-out';
  const faixa = document.querySelector('[data-cr-heroi]');
  let visivel = false, anim;
  const passouDoTopo = () => (faixa && faixa.getClientRects().length ? faixa.getBoundingClientRect().bottom <= innerHeight * 0.25 : scrollY > 200);
  // Some quando o contato final aparece: o mesmo botão já está na tela e a barra cobriria o rodapé.
  const fim = document.querySelector('#proximo');
  const chegouNoFim = () => !!fim && fim.getBoundingClientRect().top < innerHeight * 0.85;
  const atualizar = () => {
    const mostrar = passouDoTopo() && !chegouNoFim() && !algumModalAberto();
    if (mostrar === visivel) return;
    visivel = mostrar;
    anim?.cancel();
    if (mostrar) { barra.hidden = false; barra.inert = false; barra.removeAttribute('aria-hidden'); }
    else { barra.inert = true; barra.setAttribute('aria-hidden', 'true'); }
    const quadros = reduzMovimento.matches
      ? [{ opacity: 0 }, { opacity: 1 }]
      : [{ opacity: 0, transform: 'translate(-50%, 0.5rem)' }, { opacity: 1, transform: 'translate(-50%, 0)' }];
    anim = barra.animate(quadros, { duration: 200, easing: ease, direction: mostrar ? 'normal' : 'reverse', fill: 'both' });
    anim.onfinish = () => { if (!visivel) barra.hidden = true; };
  };
  addEventListener('scroll', porFrame(atualizar), { passive: true });
  addEventListener('resize', atualizar);
  aoMudarModal(atualizar);
  atualizar();
})();

/* ---------------------------------------------------------------- revelação ao rolar + atmosferas */
// Títulos e cartões sobem (translate --black-motion-distance) com fade quando entram na tela,
// com stagger nos grupos. As "atmosferas" (luzes, nuvens) somem suavemente quando a seção sai por cima.
(function movimento() {
  const pagina = document.querySelector('body.campanha-black-2026');
  if (!pagina || !temIO || typeof Element.prototype.animate !== 'function') return;
  const estilo = getComputedStyle(pagina);
  const v = (p) => estilo.getPropertyValue(p).trim();
  const duracao = ms(v('--black-motion-duration'));
  const stagger = ms(v('--black-motion-stagger'));
  const staggerMax = ms(v('--black-motion-stagger-limit'));
  const distancia = v('--black-motion-distance');
  const ease = v('--black-scroll-ease');
  const margem = v('--black-motion-observer-margin');
  const inicioSaida = parseFloat(v('--black-motion-exit-start'));

  // Palco do hero: as animações ambiente só rodam enquanto ele está na tela.
  const palco = pagina.querySelector('.black-stage');
  if (palco) {
    let naTela = false;
    const sinc = () => { palco.dataset.ambientPlaying = String(naTela && !document.hidden && !reduzMovimento.matches && !algumModalAberto()); };
    new IntersectionObserver(([e]) => { naTela = e.isIntersecting; sinc(); }).observe(palco);
    aoMudarModal(sinc);
    document.addEventListener('visibilitychange', sinc);
    reduzMovimento.addEventListener('change', sinc);
  }

  const revelar = new Map();
  const registrar = (el, atraso = 0) => {
    if (!(el instanceof HTMLElement) || el.closest('dialog') || revelar.has(el)) return;
    revelar.set(el, { el, atraso, soOpacidade: el.matches('.plus-story-heading'), visto: false });
  };
  pagina.querySelectorAll('.plus-story-heading, .plus-bento-heading, .black-formations-heading, .black-community-heading, .black-community-invite, .black-reveal-content, .black-footer-invitation, .alunos-upgrade-heading, .alunos-upgrade-cta, .black-aovivo-heading, .black-paulo-plus')
    .forEach((el) => registrar(el));
  registrar(pagina.querySelector('.black-experts-heading'));
  registrar(pagina.querySelector('#para-voce .black-section-title')?.parentElement?.parentElement ?? null);
  registrar(pagina.querySelector('.black-faq')?.previousElementSibling ?? null);
  pagina.querySelectorAll('[data-black-revela]').forEach((el) => registrar(el));
  ['.black-aovivo-card', '.alunos-upgrade-grid > *', '.plus-tile', '.black-experts-grid > figure', '#para-voce article', '.black-faq > details', '[data-black-revela-grupo] > *']
    .forEach((sel) => pagina.querySelectorAll(sel).forEach((el, i) => registrar(el, Math.min(i * stagger, staggerMax))));

  const concluir = (r) => {
    r.visto = true;
    if (r.anim) { r.anim.onfinish = null; r.anim.cancel(); r.anim = undefined; }
    delete r.el.dataset.blackReveal; delete r.el.dataset.blackRevealMode;
    io.unobserve(r.el);
  };
  const io = new IntersectionObserver((es) => {
    es.forEach((e) => {
      const r = revelar.get(e.target);
      if (!e.isIntersecting || !r || r.visto) return;
      io.unobserve(r.el); r.visto = true;
      if (reduzMovimento.matches || r.el.contains(document.activeElement)) { concluir(r); return; }
      r.el.dataset.blackReveal = 'entering';
      const de = { opacity: 0, ...(!r.soOpacidade && { transform: `translate3d(0, ${distancia}, 0)` }) };
      const para = { opacity: 1, ...(!r.soOpacidade && { transform: 'translate3d(0, 0, 0)' }) };
      r.anim = r.el.animate([de, para], { duration: duracao, delay: r.atraso, easing: ease, fill: 'both' });
      r.anim.onfinish = () => concluir(r);
    });
  }, { rootMargin: `0px 0px ${margem} 0px`, threshold: 0 });
  // Só anima o que ainda está abaixo da dobra no carregamento.
  [...revelar.values()].map((r) => ({ r, abaixo: r.el.getBoundingClientRect().top >= innerHeight })).forEach(({ r, abaixo }) => {
    if (reduzMovimento.matches || !abaixo) { r.visto = true; return; }
    if (r.soOpacidade) r.el.dataset.blackRevealMode = 'opacity';
    r.el.dataset.blackReveal = 'pending';
    io.observe(r.el);
  });

  // Atmosferas: opacidade = smoothstep(bottom da seção / (altura da viewport × exit-start)).
  const cenas = [];
  const cena = (seletor, camadas) => {
    const limite = pagina.querySelector(seletor);
    if (!limite) return;
    cenas.push({ limite, camadas: [...limite.querySelectorAll(camadas)].map((el) => ({
      el, original: el.style.getPropertyValue('opacity'), prioridade: el.style.getPropertyPriority('opacity'),
      opacidade: 1, soQuandoFixa: el.matches('.course-universe-cloud'),
    })) });
  };
  cena('.plus-story', '.plus-story-atmosphere');
  cena('.black-course-universe', '.course-universe-light, .course-universe-cloud');
  cena('.black-reveal', '.black-reveal-atmosphere, .black-reveal-satellites');
  const ativas = new Set();
  const restaurar = () => cenas.forEach(({ camadas }) => camadas.forEach((c) => {
    if (c.original) c.el.style.setProperty('opacity', c.original, c.prioridade); else c.el.style.removeProperty('opacity');
    c.opacidade = 1;
  }));
  const desenhar = () => {
    quadro = 0;
    if (reduzMovimento.matches || document.hidden) return;
    const altura = innerHeight * inicioSaida;
    ativas.forEach((c) => {
      const r = c.limite.getBoundingClientRect();
      const t = r.top < 0 ? Math.max(0, Math.min(1, r.bottom / altura)) : 1;
      const op = t * t * (3 - 2 * t);
      c.camadas.forEach((k) => {
        const alvo = k.el.contains(document.activeElement) || (k.soQuandoFixa && !c.limite.hasAttribute('data-motion-ready')) ? 1 : op;
        if (Math.abs(alvo - k.opacidade) < 0.001) return;
        k.el.style.opacity = String(alvo); k.opacidade = alvo;
      });
    });
  };
  let quadro = 0;
  const pedir = () => { if (!quadro && !reduzMovimento.matches && !document.hidden) quadro = requestAnimationFrame(desenhar); };
  const ioCenas = new IntersectionObserver((es) => {
    es.forEach((e) => { const c = cenas.find((x) => x.limite === e.target); if (c) (e.isIntersecting ? ativas.add(c) : ativas.delete(c)); });
    pedir();
  });
  cenas.forEach(({ limite }) => ioCenas.observe(limite));
  pagina.addEventListener('focusin', (e) => { revelar.forEach((r) => r.el.contains(e.target) && concluir(r)); cancelAnimationFrame(quadro); desenhar(); });
  pagina.addEventListener('focusout', pedir);
  addEventListener('scroll', pedir, { passive: true });
  addEventListener('resize', pedir, { passive: true });
  addEventListener('pageshow', pedir);
  document.addEventListener('visibilitychange', pedir);
  reduzMovimento.addEventListener('change', () => {
    if (reduzMovimento.matches) { cancelAnimationFrame(quadro); quadro = 0; revelar.forEach(concluir); restaurar(); } else pedir();
  });
  const ro = typeof ResizeObserver === 'function' ? new ResizeObserver(pedir) : undefined;
  cenas.forEach(({ limite }) => ro?.observe(limite));
  document.fonts.ready.then(pedir);
  pedir();
})();

import('./universo.js');
