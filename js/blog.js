// Blog: aparecer ao rolar, filtro por tema, barra de leitura e índice que acompanha a leitura.
// Sem dependências; tudo funciona sem JS (o conteúdo já está no HTML).
document.documentElement.classList.add('js');

// Aparecer ao rolar, com um pequeno atraso em sequência para os cartões da mesma linha.
const revelaveis = [...document.querySelectorAll('.bl-revela, .bl-grade > .bl-card')];
if ('IntersectionObserver' in window) {
  const io = new IntersectionObserver((entradas) => {
    entradas.forEach((en) => {
      if (!en.isIntersecting) return;
      en.target.classList.add('visivel');
      io.unobserve(en.target);
    });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
  revelaveis.forEach((el) => {
    const irmaos = el.parentElement ? [...el.parentElement.children].filter((x) => x.matches('.bl-card')) : [];
    const i = irmaos.indexOf(el);
    if (i > -1) el.style.setProperty('--atraso', `${(i % 3) * 70}ms`);
    io.observe(el);
  });
} else {
  revelaveis.forEach((el) => el.classList.add('visivel'));
}

// Filtro por tema na página do blog.
const grade = document.querySelector('[data-bl-grade]');
if (grade) {
  const chips = [...document.querySelectorAll('[data-filtro]')];
  const vazio = document.querySelector('[data-bl-vazio]');
  chips.forEach((chip) => chip.addEventListener('click', () => {
    const f = chip.dataset.filtro;
    chips.forEach((c) => c.setAttribute('aria-pressed', String(c === chip)));
    let n = 0;
    [...grade.children].forEach((card) => {
      const mostra = f === 'todos' || card.dataset.cat === f;
      card.hidden = !mostra;
      if (mostra) { n++; card.classList.add('visivel'); }
    });
    if (vazio) vazio.hidden = n > 0;
  }));
}

// Barra de leitura e índice ativo no artigo.
const barra = document.querySelector('[data-bl-progresso]');
const texto = document.querySelector('.bl-texto');
if (barra && texto) {
  const links = [...document.querySelectorAll('.bl-toc a')];
  const titulos = links.map((a) => document.getElementById(decodeURIComponent(a.hash.slice(1))));
  let pendente = false;
  const atualizar = () => {
    pendente = false;
    const r = texto.getBoundingClientRect();
    const total = r.height - innerHeight * 0.6;
    const p = Math.min(1, Math.max(0, -r.top / (total || 1)));
    barra.style.setProperty('--p', p.toFixed(4));
    barra.setAttribute('aria-valuenow', String(Math.round(p * 100)));
    if (titulos.length) {
      let atual = 0;
      titulos.forEach((h, i) => { if (h && h.getBoundingClientRect().top < innerHeight * 0.3) atual = i; });
      links.forEach((a, i) => a.setAttribute('aria-current', String(i === atual)));
    }
  };
  addEventListener('scroll', () => { if (!pendente) { pendente = true; requestAnimationFrame(atualizar); } }, { passive: true });
  addEventListener('resize', atualizar);
  atualizar();
}

// Passo a passo: cada etapa acende quando chega no meio da tela, e a linha cresce junto com a leitura.
const sequencias = [...document.querySelectorAll('[data-bl-passos]')];
if (sequencias.length) {
  const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let fila = false;
  const passo = () => {
    fila = false;
    const meio = innerHeight * 0.62;
    sequencias.forEach((seq) => {
      const itens = seq.matches('.bl-passos') ? [...seq.children] : null;
      if (!itens) {
        if (seq.getBoundingClientRect().top < meio) seq.classList.add('ativo');
        return;
      }
      let acesos = 0;
      itens.forEach((li) => {
        const on = calmo || li.getBoundingClientRect().top < meio;
        li.classList.toggle('ativo', on);
        if (on) acesos++;
      });
      seq.style.setProperty('--prog', itens.length > 1 ? Math.max(0, acesos - 1) / (itens.length - 1) : acesos);
    });
  };
  addEventListener('scroll', () => { if (!fila) { fila = true; requestAnimationFrame(passo); } }, { passive: true });
  addEventListener('resize', passo);
  passo();
}

// Números que contam até o valor quando aparecem (16% → conta de 0 a 16).
const contadores = [...document.querySelectorAll('.bl-conta')];
if (contadores.length && 'IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const io2 = new IntersectionObserver((ents) => ents.forEach(({ target: el, isIntersecting }) => {
    if (!isIntersecting) return;
    io2.unobserve(el);
    const alvoTxt = el.dataset.alvo;
    const decimal = /[.,]/.test(alvoTxt) ? alvoTxt.split(/[.,]/)[1].length : 0;
    const sep = alvoTxt.includes(',') ? ',' : '.';
    const alvo = parseFloat(alvoTxt.replace(',', '.'));
    const t0 = performance.now();
    const dur = 1100;
    const quadro = (agora) => {
      const k = Math.min(1, (agora - t0) / dur);
      const v = alvo * (1 - Math.pow(1 - k, 3));
      el.textContent = v.toFixed(decimal).replace('.', sep);
      if (k < 1) requestAnimationFrame(quadro); else el.textContent = alvoTxt;
    };
    requestAnimationFrame(quadro);
  }), { threshold: 0.6 });
  contadores.forEach((el) => io2.observe(el));
}
