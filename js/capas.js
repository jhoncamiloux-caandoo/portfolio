// Capas reais dos cases na home: a imagem nunca passa por baixo do texto do card.
// A altura da capa acompanha o espaço que sobra acima do texto, em qualquer largura de tela.
const cards = [...document.querySelectorAll('.ins-form')].filter((li) => li.querySelector('.cr-mock--foto'));
const ajustar = (li) => {
  const capa = li.querySelector('.ins-form-video');
  const texto = li.querySelector('.ins-form-area') || li.querySelector('.ins-form-corpo');
  if (!capa || !texto) return;
  if (getComputedStyle(capa).position !== 'absolute') { capa.style.removeProperty('height'); return; }
  const topoCard = li.getBoundingClientRect().top;
  const topoCapa = capa.offsetTop;
  const livre = texto.getBoundingClientRect().top - topoCard - topoCapa - 14;
  capa.style.height = `${livre < 80 ? 0 : Math.round(livre)}px`;
};
if (cards.length) {
  const tudo = () => cards.forEach(ajustar);
  const ro = 'ResizeObserver' in window ? new ResizeObserver(tudo) : null;
  cards.forEach((li) => { ro?.observe(li); ro?.observe(li.querySelector('.ins-form-corpo') || li); });
  new MutationObserver(() => { tudo(); setTimeout(tudo, 450); }).observe(document.querySelector('.ins-forms-lista') || document.body, { attributes: true, subtree: true, attributeFilter: ['data-ativa'] });
  addEventListener('resize', tudo);
  document.fonts?.ready.then(tudo);
  tudo();
}
