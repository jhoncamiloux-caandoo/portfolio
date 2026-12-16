// Página de cases: filtros por tema (Growth & CRO, AI products, Design systems…).
// O filtro escolhido vai para o endereço (#filtro=ia) para dar para compartilhar; #case-ds abre direto no case.
const grupo = document.querySelector('[data-cr-filtros]');
const casos = [...document.querySelectorAll('.cr-caso')];
const indice = [...document.querySelectorAll('.cr-indice a')];
const vazio = document.querySelector('[data-cr-vazio]');
const conta = document.querySelector('[data-cr-conta]');

if (grupo) {
  const botoes = [...grupo.querySelectorAll('[data-filtro]')];
  const reduz = matchMedia('(prefers-reduced-motion: reduce)');

  const aplicar = (filtro, atualizarEndereco = true) => {
    if (!botoes.some((b) => b.dataset.filtro === filtro)) filtro = 'todos';
    botoes.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.filtro === filtro)));
    let visiveis = 0;
    const mostra = (el) => filtro === 'todos' || el.dataset.tags.split(' ').includes(filtro);
    casos.forEach((caso) => {
      const ver = mostra(caso);
      if (ver) visiveis++;
      if (ver && caso.hidden) {
        caso.hidden = false;
        if (!reduz.matches) caso.animate([{ opacity: 0, transform: 'translateY(1rem)' }, { opacity: 1, transform: 'none' }], { duration: 400, easing: 'cubic-bezier(.22,1,.36,1)' });
      } else if (!ver) caso.hidden = true;
    });
    indice.forEach((a) => { a.hidden = !mostra(a); });
    if (vazio) vazio.hidden = visiveis > 0;
    if (conta) conta.textContent = String(casos.length);
    if (atualizarEndereco) history.replaceState(null, '', filtro === 'todos' ? location.pathname + location.search : `#filtro=${filtro}`);
  };

  botoes.forEach((b) => b.addEventListener('click', () => aplicar(b.dataset.filtro)));

  const doEndereco = () => {
    const m = location.hash.match(/^#filtro=(\w+)/);
    if (m) return aplicar(m[1], false);
    aplicar('todos', false);
    if (location.hash.startsWith('#case-')) document.querySelector(location.hash)?.scrollIntoView();
  };
  addEventListener('hashchange', doEndereco);
  doEndereco();
}

// Capa em vídeo: só carrega e toca quando aparece na tela; com movimento reduzido fica a imagem parada.
const capasEmVideo = [...document.querySelectorAll('[data-capa-video]')];
if (capasEmVideo.length && 'IntersectionObserver' in window) {
  const calmo = matchMedia('(prefers-reduced-motion: reduce)');
  const io = new IntersectionObserver((es) => es.forEach(({ target: v, isIntersecting }) => {
    if (isIntersecting && !calmo.matches) v.play().catch(() => {}); else v.pause();
  }), { threshold: 0.25 });
  capasEmVideo.forEach((v) => io.observe(v));
}
