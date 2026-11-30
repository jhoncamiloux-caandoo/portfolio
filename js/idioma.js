// Idioma: lembra a escolha feita no seletor (EN · PT · ES) e, na primeira visita a uma página em inglês,
// leva para português ou espanhol se o navegador estiver nesse idioma.
// As versões de cada página vêm dos <link rel="alternate" hreflang> do <head>.
(function () {
  var atual = (document.documentElement.lang || 'en').slice(0, 2);
  var salvo = null;
  try { salvo = localStorage.getItem('idioma'); } catch (e) {}

  document.addEventListener('click', function (e) {
    var link = e.target.closest && e.target.closest('[data-idioma]');
    if (!link) return;
    try { localStorage.setItem('idioma', link.getAttribute('data-idioma')); } catch (err) {}
  });

  // Só redireciona a partir das páginas em inglês (links diretos para PT e ES são respeitados).
  if (atual !== 'en' || /[?&]lang=en\b/.test(location.search)) return;
  var alvo = salvo;
  if (!alvo) {
    var nav = ((navigator.languages && navigator.languages[0]) || navigator.language || 'en').slice(0, 2).toLowerCase();
    alvo = nav === 'pt' || nav === 'es' ? nav : 'en';
  }
  if (alvo === 'en') return;
  var versao = document.querySelector('link[rel="alternate"][hreflang^="' + alvo + '"]');
  if (versao) location.replace(versao.getAttribute('href') + location.hash);
})();
