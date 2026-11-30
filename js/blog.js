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
