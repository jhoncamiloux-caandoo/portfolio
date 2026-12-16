"""Blog do portfólio: gera a página do blog e um HTML por artigo, em EN, PT e ES.

Fonte dos textos: _fonte/blog-dados/pt.json (exportado do site antigo, Site 2026) e as traduções
em _fonte/blog-dados/en|es/<slug>.json. Rodar: python3 _fonte/blog.py (o montar.py também chama).

Saída (links limpos, o GitHub Pages entrega o .html):
  blog/index.html, blog/<slug>.html          inglês
  blog/pt/index.html, blog/pt/<slug>.html    português (idioma original dos artigos)
  blog/es/index.html, blog/es/<slug>.html    espanhol
Também escreve sitemap.xml e robots.txt na raiz.

SEO: title e description por página, canonical, hreflang (pt-BR, en, es, x-default), Open Graph, Twitter,
JSON-LD (Blog, BlogPosting, BreadcrumbList, Person) e o resumo "Em resumo" no topo de cada artigo.
Velocidade: um CSS próprio e pequeno (css/blog.css), um JS pequeno (js/blog.js), imagens com tamanho
declarado, capa do artigo com prioridade alta e o resto com carregamento preguiçoso."""

import hashlib
import html
import json
import re
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / '_fonte' / 'blog-dados'
SITE = 'https://jhoncamiloux-caandoo.github.io/portfolio/'
IDIOMAS = ['en', 'pt', 'es']
HTML_LANG = {'en': 'en', 'pt': 'pt-BR', 'es': 'es'}
OG_LOCALE = {'en': 'en_US', 'pt': 'pt_BR', 'es': 'es_ES'}

# Páginas do portfólio em cada idioma (links limpos).
HOME = {'en': '', 'pt': 'pt', 'es': 'es'}
CASES = {'en': 'work', 'pt': 'trabalhos', 'es': 'proyectos'}

CATEGORIAS = {
    'ai': {'en': 'AI + Design', 'pt': 'IA + Design', 'es': 'IA + Diseño'},
    'ux': {'en': 'Product Design & UX', 'pt': 'Product Design e UX', 'es': 'Product Design y UX'},
    'growth': {'en': 'Growth & CRO', 'pt': 'Growth e CRO', 'es': 'Growth y CRO'},
    'ds': {'en': 'Design Systems', 'pt': 'Design Systems', 'es': 'Design Systems'},
    'career': {'en': 'Career', 'pt': 'Carreira', 'es': 'Carrera'},
}
ORDEM_CAT = ['ai', 'growth', 'ux', 'ds', 'career']

T = {
    'en': {
        'blog': 'Blog', 'home': 'Home', 'cases': 'Cases', 'contato': 'Get in touch',
        'titulo_blog': 'Blog · Product, growth and AI · Jhon Camilo Rios',
        'desc_blog': 'Articles by Jhon Camilo Rios, Senior Product Designer for growth, on product design, growth, CRO, design systems and AI, written from real product work.',
        'eyebrow': 'Blog · Product, growth and AI',
        'h1a': 'Notes from someone', 'h1b': 'who ships product.',
        'lead': 'Product design, growth, CRO and AI, written from real work: what I tested, what moved the numbers and what I would do again.',
        'artigos': 'articles', 'temas': 'topics', 'desde': 'since 2024',
        'todos': 'All', 'destaque': 'Latest article', 'ler': 'Read article', 'min': 'min read',
        'todos_artigos': 'All articles', 'resumo': 'In short', 'indice': 'On this page',
        'atualizado': 'Updated', 'fontes': 'Sources', 'mais': 'Keep reading', 'tambem_medium': 'Also published on Medium',
        'autor_cargo': 'Senior Product Designer, Growth',
        'autor_bio': 'Over 10 years connecting UX/UI, conversion strategy, technology and AI. Today at Clint, a sales CRM with AI agents, designing products, landing pages and tools that turn attention into revenue.',
        'ver_cases': 'See my case studies', 'agendar': 'Book a call',
        'cta_titulo': 'Want to apply this to your product?', 'cta_texto': 'Let\'s talk about where design can move your numbers.',
        'vazio': 'No articles in this topic yet.', 'filtro': 'Filter by topic',
        'ler_tambem': 'Read next:', 'progresso': 'Reading progress',
    },
    'pt': {
        'blog': 'Blog', 'home': 'Início', 'cases': 'Cases', 'contato': 'Fale comigo',
        'titulo_blog': 'Blog · Produto, growth e IA · Jhon Camilo Rios',
        'desc_blog': 'Artigos de Jhon Camilo Rios, Senior Product Designer de Growth, sobre product design, growth, CRO, design systems e IA, escritos a partir de trabalho real de produto.',
        'eyebrow': 'Blog · Produto, growth e IA',
        'h1a': 'Anotações de quem', 'h1b': 'coloca produto no ar.',
        'lead': 'Product design, growth, CRO e IA, escritos a partir do trabalho de verdade: o que testei, o que mexeu nos números e o que eu faria de novo.',
        'artigos': 'artigos', 'temas': 'temas', 'desde': 'desde 2024',
        'todos': 'Todos', 'destaque': 'Artigo mais recente', 'ler': 'Ler artigo', 'min': 'min de leitura',
        'todos_artigos': 'Todos os artigos', 'resumo': 'Em resumo', 'indice': 'Nesta página',
        'atualizado': 'Atualizado em', 'fontes': 'Fontes', 'mais': 'Continue lendo', 'tambem_medium': 'Também publicado no Medium',
        'autor_cargo': 'Senior Product Designer de Growth',
        'autor_bio': 'Mais de 10 anos conectando UX/UI, estratégia de conversão, tecnologia e IA. Hoje na Clint, um CRM de vendas com agentes de IA, desenhando produto, landing pages e ferramentas que transformam atenção em receita.',
        'ver_cases': 'Ver meus cases', 'agendar': 'Agendar conversa',
        'cta_titulo': 'Quer aplicar isso no seu produto?', 'cta_texto': 'Vamos conversar sobre onde o design pode mexer nos seus números.',
        'vazio': 'Ainda não há artigos neste tema.', 'filtro': 'Filtrar por tema',
        'ler_tambem': 'Leia também:', 'progresso': 'Progresso da leitura',
    },
    'es': {
        'blog': 'Blog', 'home': 'Inicio', 'cases': 'Cases', 'contato': 'Hablemos',
        'titulo_blog': 'Blog · Producto, growth e IA · Jhon Camilo Rios',
        'desc_blog': 'Artículos de Jhon Camilo Rios, Senior Product Designer de Growth, sobre product design, growth, CRO, design systems e IA, escritos desde el trabajo real de producto.',
        'eyebrow': 'Blog · Producto, growth e IA',
        'h1a': 'Notas de alguien', 'h1b': 'que lanza producto.',
        'lead': 'Product design, growth, CRO e IA, escritos desde el trabajo real: lo que probé, lo que movió los números y lo que volvería a hacer.',
        'artigos': 'artículos', 'temas': 'temas', 'desde': 'desde 2024',
        'todos': 'Todos', 'destaque': 'Artículo más reciente', 'ler': 'Leer artículo', 'min': 'min de lectura',
        'todos_artigos': 'Todos los artículos', 'resumo': 'En resumen', 'indice': 'En esta página',
        'atualizado': 'Actualizado el', 'fontes': 'Fuentes', 'mais': 'Sigue leyendo', 'tambem_medium': 'También publicado en Medium',
        'autor_cargo': 'Senior Product Designer de Growth',
        'autor_bio': 'Más de 10 años conectando UX/UI, estrategia de conversión, tecnología e IA. Hoy en Clint, un CRM de ventas con agentes de IA, diseñando producto, landing pages y herramientas que convierten atención en ingresos.',
        'ver_cases': 'Ver mis cases', 'agendar': 'Agendar llamada',
        'cta_titulo': '¿Quieres aplicar esto en tu producto?', 'cta_texto': 'Hablemos de dónde el diseño puede mover tus números.',
        'vazio': 'Aún no hay artículos en este tema.', 'filtro': 'Filtrar por tema',
        'ler_tambem': 'Lee también:', 'progresso': 'Progreso de lectura',
    },
}
MESES = {
    'en': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
    'pt': ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'],
    'es': ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'],
}
AGENDA = 'https://calendar.google.com/calendar/u/0/appointments/schedules/AcZssZ1kwaO--x29if04lpDX4L4Tpp0FT2varqm6DV6gwIvoKGJYTjxM1TYRtj_ONi9pK8kYHLDlRtp3'
SAME_AS = ['https://www.linkedin.com/in/jhon-camilo-rios/', 'https://www.behance.net/CamiloRiosQuintero', 'https://medium.com/@jhoncamiloux']
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent))
from montar import LINKEDIN, LOGO_PATHS  # o logo oficial, o mesmo da home e dos cases
LOGO = f'<svg viewBox="0 0 451 450" fill="#6670FF" aria-hidden="true">{LOGO_PATHS}</svg>'
BANDEIRAS = {
    'en': '<rect width="24" height="24" fill="#fff"/><g fill="#B22234"><rect width="24" height="1.85"/><rect y="3.7" width="24" height="1.85"/><rect y="7.4" width="24" height="1.85"/><rect y="11.1" width="24" height="1.85"/><rect y="14.8" width="24" height="1.85"/><rect y="18.5" width="24" height="1.85"/><rect y="22.2" width="24" height="1.8"/></g><rect width="11" height="12.95" fill="#3C3B6E"/>',
    'pt': '<rect width="24" height="24" fill="#009B3A"/><path d="M12 4.2 22 12l-10 7.8L2 12Z" fill="#FEDF00"/><circle cx="12" cy="12" r="4.4" fill="#002776"/>',
    'es': '<rect width="24" height="12" fill="#FCD116"/><rect y="12" width="24" height="6" fill="#003893"/><rect y="18" width="24" height="6" fill="#CE1126"/>',
}
ATUAL = ' aria-current="true"'
NOME_IDIOMA = {'en': 'English', 'pt': 'Português', 'es': 'Español'}
SETA = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14"/><path d="m13 6 6 6-6 6"/></svg>'
SETA_DIAG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7"/><path d="M8 7h9v9"/></svg>'


# ------------------------------------------------------------------ dados
def carregar():
    base = json.loads((DADOS / 'pt.json').read_text(encoding='utf-8'))
    posts = {}
    for p in base:
        por_idioma = {'pt': p}
        for L in ('en', 'es'):
            arq = DADOS / L / f"{p['slug']}.json"
            if arq.exists():
                tr = json.loads(arq.read_text(encoding='utf-8'))
                q = dict(p)
                for k in ('title', 'description', 'updateNote', 'summary', 'blocks'):
                    if k in tr:
                        q[k] = tr[k]
                q.pop('seoTitle', None)
                q.pop('seoDescription', None)
                por_idioma[L] = q
        posts[p['slug']] = por_idioma
    return dict(sorted(posts.items(), key=lambda kv: kv[1]['pt']['date'], reverse=True))


# ------------------------------------------------------------------ caminhos
def pasta(L):
    return 'blog/' if L == 'en' else f'blog/{L}/'


def raiz(L):
    return '../' if L == 'en' else '../../'


def url_post(L, slug):
    return f'{SITE}{pasta(L)}{slug}'


def url_indice(L):
    return f'{SITE}{pasta(L)}'


def versao(caminho):
    arq = RAIZ / caminho
    return hashlib.md5(arq.read_bytes()).hexdigest()[:8] if arq.exists() else '0'


def asset(L, src):
    """/blog/x.webp do site antigo vira assets/blog/x.webp aqui."""
    return f'{raiz(L)}assets{src}'


def e(t):
    return html.escape(str(t or ''), quote=True)


def data_fmt(L, iso):
    a, m, d = iso.split('-')
    mes = MESES[L][int(m) - 1]
    return f'{mes} {int(d)}, {a}' if L == 'en' else f'{int(d)} {mes} {a}'


def slugify(t):
    import unicodedata
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode()
    t = re.sub(r'[^\w\s-]', '', t.lower())
    t = re.sub(r'[\s_]+', '-', t).strip('-')
    return t[:60] or 'secao'


# ------------------------------------------------------------------ peças comuns
def cabeca(L, titulo, desc, canonical, alternates, og_tipo, imagem, extra=''):
    alt = ''.join(f'<link rel="alternate" hreflang="{HTML_LANG[k]}" href="{v}">' for k, v in alternates.items())
    if 'en' in alternates:
        alt += f'<link rel="alternate" hreflang="x-default" href="{alternates["en"]}">'
    r = raiz(L)
    return f'''<!DOCTYPE html>
<html lang="{HTML_LANG[L]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canonical}">
{alt}
<meta name="author" content="Jhon Camilo Rios">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="{og_tipo}">
<meta property="og:site_name" content="Jhon Camilo Rios">
<meta property="og:locale" content="{OG_LOCALE[L]}">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canonical}">
{f'<meta property="og:image" content="{imagem}"><meta name="twitter:image" content="{imagem}">' if imagem else ''}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(titulo)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="theme-color" content="#f4f5fb">
<link rel="icon" href="{r}assets/img/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{r}assets/fonts/BricolageGrotesque-Variable.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{r}assets/fonts/DMSans-Variable.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}css/blog.css?v={versao('css/blog.css')}">
{extra}
<script>document.documentElement.classList.add("js")</script>
<script src="{r}js/idioma.js"></script>
</head>
'''


def topo(L, idiomas_links):
    r = raiz(L)
    t = T[L]
    seletor = ''.join(
        f'<a href="{href}" hreflang="{HTML_LANG[k]}" lang="{HTML_LANG[k]}" data-idioma="{k}" title="{NOME_IDIOMA[k]}" aria-label="{NOME_IDIOMA[k]}"'
        f'{ATUAL if k == L else ""}><svg viewBox="0 0 24 24" aria-hidden="true">{BANDEIRAS[k]}</svg></a>'
        for k, href in idiomas_links.items())
    return f'''<a class="bl-pular" href="#conteudo">Skip to content</a>
<header class="bl-topo">
  <a class="bl-marca" href="{r}{HOME[L] or './'}" aria-label="Jhon Camilo Rios, {t['home']}">{LOGO}<span>Jhon</span></a>
  <nav class="bl-menu" aria-label="Main">
    <a href="{r}{HOME[L] or './'}">{t['home']}</a><a href="{r}{CASES[L]}">{t['cases']}</a><a href="{r}{pasta(L)}" aria-current="page">{t['blog']}</a>
  </nav>
  <nav class="bl-idiomas" aria-label="Language">{seletor}</nav>
  <a class="bl-topo-cta" href="{AGENDA}" target="_blank" rel="noopener">{t['contato']}</a>
</header>
'''


def rodape(L, idiomas_links):
    t_cargo = T[L]['autor_cargo']
    seletor = ''.join(f'<a href="{href}" hreflang="{HTML_LANG[k]}" data-idioma="{k}" aria-label="{NOME_IDIOMA[k]}"><svg viewBox="0 0 24 24" aria-hidden="true">{BANDEIRAS[k]}</svg></a>' for k, href in idiomas_links.items())
    return f'''<footer class="bl-rodape"><span class="rodape-nome"><span>Jhon Camilo Rios</span><a class="rodape-linkedin" href="{SAME_AS[0]}" target="_blank" rel="noopener" aria-label="LinkedIn" title="LinkedIn"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">{LINKEDIN}</svg></a></span><nav class="bl-idiomas" aria-label="Language">{seletor}</nav><span>{t_cargo} · {date.today().year}</span></footer>
<script src="{raiz(L)}js/blog.js?v={versao('js/blog.js')}" defer></script>
</body>
</html>
'''


def jsonld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace('</', '<\\/') + '</script>'


PESSOA = {'@type': 'Person', 'name': 'Jhon Camilo Rios', 'jobTitle': 'Senior Product Designer, Growth', 'url': SITE, 'sameAs': SAME_AS}


def cartao(L, p, destaque=False):
    t = T[L]
    capa = p.get('cover')
    img = ''
    if capa:
        menor = asset(L, re.sub(r'\.webp$', '-800.webp', capa))
        maior = asset(L, capa)
        img = (f'<span class="bl-card-capa"><img src="{menor}" srcset="{menor} 800w, {maior} 1600w" '
               f'sizes="{"(min-width: 900px) 55vw, 100vw" if destaque else "(min-width: 900px) 30vw, 100vw"}" '
               f'width="800" height="450" alt="" loading="{"eager" if destaque else "lazy"}" decoding="async"></span>')
    cat = CATEGORIAS[p['category']][L]
    selo = f'<span class="bl-card-selo">{t["destaque"]}</span>' if destaque else ''
    return (f'<a class="bl-card{" bl-card--destaque" if destaque else ""}" href="{p["slug"]}" data-cat="{p["category"]}">'
            f'{img}<span class="bl-card-corpo">'
            f'{selo}'
            f'<span class="bl-card-meta"><b>{cat}</b><span>{data_fmt(L, p["date"])} · {p["readMinutes"]} {t["min"]}</span></span>'
            f'<span class="bl-card-titulo">{e(p["title"])}</span>'
            f'<span class="bl-card-desc">{e(p["description"])}</span>'
            f'<span class="bl-card-ler">{t["ler"]} {SETA}</span></span></a>')


# ------------------------------------------------------------------ página do blog
def pagina_indice(L, posts):
    t = T[L]
    lista = [v[L] for v in posts.values() if L in v]
    links_idioma = {k: f'{raiz(L)}{pasta(k)}' for k in IDIOMAS}
    alternates = {k: url_indice(k) for k in IDIOMAS}
    capa = f'{SITE}assets{lista[0]["cover"]}' if lista and lista[0].get('cover') else None
    contagem = {c: sum(1 for p in lista if p['category'] == c) for c in ORDEM_CAT}
    chips = f'<button type="button" class="bl-chip" aria-pressed="true" data-filtro="todos">{t["todos"]}<span>{len(lista)}</span></button>' + ''.join(
        f'<button type="button" class="bl-chip" aria-pressed="false" data-filtro="{c}">{CATEGORIAS[c][L]}<span>{contagem[c]}</span></button>'
        for c in ORDEM_CAT if contagem[c])
    dados = jsonld({
        '@context': 'https://schema.org',
        '@graph': [
            {'@type': 'Blog', '@id': url_indice(L) + '#blog', 'name': t['titulo_blog'], 'description': t['desc_blog'],
             'url': url_indice(L), 'inLanguage': HTML_LANG[L], 'author': PESSOA,
             'blogPost': [{'@type': 'BlogPosting', 'headline': p['title'], 'url': url_post(L, p['slug']),
                           'datePublished': p['date'], 'dateModified': p.get('updated') or p['date']} for p in lista]},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': t['home'], 'item': SITE + HOME[L]},
                {'@type': 'ListItem', 'position': 2, 'name': t['blog'], 'item': url_indice(L)}]},
        ]})
    corpo = f'''<body class="bl-pagina">
{topo(L, links_idioma)}
<main id="conteudo" class="bl-miolo">
<section class="bl-heroi" aria-labelledby="bl-titulo">
  <p class="bl-eyebrow"><span></span>{t['eyebrow']}</p>
  <h1 id="bl-titulo" class="bl-cinetico"><span>{t['h1a']}</span> <em>{t['h1b']}</em></h1>
  <p class="bl-lead">{t['lead']}</p>
  <ul class="bl-numeros"><li><b>{len(lista)}</b> {t['artigos']}</li><li><b>{sum(1 for c in contagem.values() if c)}</b> {t['temas']}</li><li>{t['desde']}</li></ul>
</section>
{cartao(L, lista[0], destaque=True) if lista else ''}
<section class="bl-lista" aria-label="{t['todos_artigos']}">
  <div class="bl-filtros" role="group" aria-label="{t['filtro']}">{chips}</div>
  <div class="bl-grade" data-bl-grade>{''.join(cartao(L, p) for p in lista[1:])}</div>
  <p class="bl-vazio" data-bl-vazio hidden>{t['vazio']}</p>
</section>
{cta(L)}
</main>
'''
    return cabeca(L, t['titulo_blog'], t['desc_blog'], url_indice(L), alternates, 'website', capa, dados) + corpo + rodape(L, links_idioma)


def cta(L):
    t = T[L]
    r = raiz(L)
    return f'''<section class="bl-cta bl-revela">
  <div><h2>{t['cta_titulo']}</h2><p>{t['cta_texto']}</p></div>
  <div class="bl-cta-acoes"><a class="bl-btn bl-btn--lima" href="{AGENDA}" target="_blank" rel="noopener">{t['agendar']} {SETA}</a><a class="bl-btn bl-btn--linha" href="{r}{CASES[L]}">{t['ver_cases']}</a></div>
</section>'''


# ------------------------------------------------------------------ artigo
def texto_de(v):
    if isinstance(v, str):
        return v
    if isinstance(v, dict):
        partes = [v.get(k) for k in ('label', 'title', 'name', 'text', 'value', 'body', 'note') if isinstance(v.get(k), str)]
        return ' · '.join(partes)
    return ''


NUMERO = re.compile(r'^(\D{0,12}?)(\d+(?:[.,]\d+)?)(\s?%|x|X| mil| milhões| bilhões| million| billion| millones)?')


def com_contador(t):
    """Destaca o número do começo da frase e deixa o JS contar até ele quando aparece."""
    m = NUMERO.match(t)
    if not m or len(m.group(2)) > 6:
        return e(t)
    antes, num, suf = m.group(1), m.group(2), m.group(3) or ''
    return f'{e(antes)}<b class="bl-conta" data-alvo="{e(num)}">{e(num)}</b><b>{e(suf)}</b>{e(t[m.end():])}'


def bloco_cena(b):
    """Cenas animadas do site antigo, refeitas em motion leve: passo a passo, cadeia de processo,
    antes e depois e números que contam. Tudo vem dos textos da própria cena."""
    d = b.get('data') or {}
    titulo = d.get('title') or d.get('heading') or d.get('lead') or ''
    paras = [d[k] for k in ('body', 'text', 'note', 'caption', 'subtitle') if isinstance(d.get(k), str) and d.get(k)]
    if d.get('lead') and d.get('lead') != titulo:
        paras.insert(0, d['lead'])
    itens = []
    for k in ('items', 'steps', 'tips', 'lines', 'labels', 'floors', 'cards', 'questions', 'rows', 'points', 'stats'):
        if isinstance(d.get(k), list):
            itens += [x for x in (texto_de(i) for i in d[k]) if x]
    if not itens and all(isinstance(d.get(k), str) for k in ('a', 'b')):
        itens = [d[k] for k in ('a', 'b', 'c', 'd') if isinstance(d.get(k), str)]
    fecho = d.get('close') if isinstance(d.get('close'), str) else ''
    h = f'<p class="bl-cena-titulo">{e(titulo)}</p>' if titulo else ''
    h += ''.join(f'<p>{e(p)}</p>' for p in paras)
    if isinstance(d.get('before'), str) and isinstance(d.get('after'), str):
        h += (f'<div class="bl-antes-depois" data-bl-passos><div><small>{e(d.get("beforeLabel") or "Antes")}</small><p>{e(d["before"])}</p></div>'
              f'<i aria-hidden="true"></i><div><small>{e(d.get("afterLabel") or "Depois")}</small><p>{e(d["after"])}</p></div></div>')
    elif itens and all(len(x) <= 30 for x in itens) and 2 <= len(itens) <= 6:
        h += '<ol class="bl-cadeia" data-bl-passos>' + ''.join(f'<li style="--n:{n}"><span>{e(x)}</span></li>' for n, x in enumerate(itens)) + '</ol>'
    elif itens:
        h += '<ol class="bl-passos" data-bl-passos>' + ''.join(f'<li style="--n:{n}"><i aria-hidden="true">{n + 1:02d}</i><p>{com_contador(x)}</p></li>' for n, x in enumerate(itens[:10])) + '</ol>'
    if fecho:
        h += f'<p class="bl-cena-fecho">{e(fecho)}</p>'
    if not (titulo or paras or itens):
        return ''
    return f'<aside class="bl-cena bl-revela">{h}</aside>'


def legenda(b):
    return f'<figcaption>{e(b["caption"])}</figcaption>' if b.get('caption') else ''


def blocos(L, p, posts):
    out, toc = [], []
    t = T[L]
    for b in p['blocks']:
        tipo = b['type']
        if tipo == 'h2':
            i = slugify(b['text'])
            while i in [x[0] for x in toc]:
                i += '-2'
            toc.append((i, b['text']))
            out.append(f'<h2 id="{i}" class="bl-revela">{e(b["text"])}</h2>')
        elif tipo == 'p':
            lead = f'<strong>{e(b["lead"])}</strong> ' if b.get('lead') else ''
            if lead or b.get('text'):
                out.append(f'<p>{lead}{e(b.get("text", ""))}</p>')
        elif tipo == 'ul':
            out.append('<ul>' + ''.join(f'<li>{e(texto_de(i))}</li>' for i in b['items']) + '</ul>')
        elif tipo == 'quote':
            out.append(f'<blockquote class="bl-revela"><p>{e(b["text"])}</p></blockquote>')
        elif tipo == 'code':
            rot = f'<span class="bl-codigo-rotulo">{e(b["label"])}</span>' if b.get('label') else ''
            out.append(f'<figure class="bl-codigo">{rot}<pre><code>{e(b["text"])}</code></pre></figure>')
        elif tipo == 'link':
            alvo = posts.get(b['slug'], {}).get(L)
            if alvo:
                out.append(f'<a class="bl-link bl-revela" href="{alvo["slug"]}"><span>{e(b["text"])}</span><b>{e(alvo["title"])}</b>{SETA}</a>')
        elif tipo == 'figure':
            out.append(f'<figure class="bl-figura bl-revela"><img src="{asset(L, b["src"])}" width="{b.get("width", 720)}" height="{b.get("height", 720)}" alt="{e(b.get("alt", ""))}" loading="lazy" decoding="async">'
                       f'{legenda(b)}</figure>')
        elif tipo == 'video':
            vids = ''.join(f'<video src="{asset(L, it["src"])}" poster="{asset(L, it.get("poster", ""))}" controls playsinline preload="none" aria-label="{e(it.get("label", ""))}"></video>' for it in b['items'])
            out.append(f'<figure class="bl-videos bl-revela">{vids}{legenda(b)}</figure>')
        elif tipo == 'visual':
            if b.get('caption'):
                out.append(f'<aside class="bl-nota bl-revela"><span class="bl-nota-icone" aria-hidden="true"></span><p>{e(b["caption"])}</p></aside>')
        elif tipo == 'scene':
            out.append(bloco_cena(b))
    return ''.join(out), toc


def relacionados(L, p, posts):
    mesmos = [v[L] for k, v in posts.items() if L in v and k != p['slug'] and v[L]['category'] == p['category']]
    outros = [v[L] for k, v in posts.items() if L in v and k != p['slug'] and v[L]['category'] != p['category']]
    return (mesmos + outros)[:3]


def pagina_post(L, p, posts):
    t = T[L]
    slug = p['slug']
    disponiveis = [k for k in IDIOMAS if k in posts[slug]]
    links_idioma = {k: (f'{raiz(L)}{pasta(k)}{slug}' if k in disponiveis else f'{raiz(L)}{pasta(k)}') for k in IDIOMAS}
    alternates = {k: url_post(k, slug) for k in disponiveis}
    titulo_seo = (p.get('seoTitle') or p['title']) + ' · Jhon Camilo Rios'
    desc_seo = p.get('seoDescription') or p['description']
    capa = p.get('cover')
    capa_abs = f'{SITE}assets{capa}' if capa else None
    corpo_html, toc = blocos(L, p, posts)
    palavras = len(re.sub(r'<[^>]+>', ' ', corpo_html).split())
    cat = CATEGORIAS[p['category']][L]
    atualizado = p.get('updated') if p.get('updated') and p.get('updated') != p['date'] else None
    dados = jsonld({
        '@context': 'https://schema.org',
        '@graph': [
            {'@type': 'BlogPosting', '@id': url_post(L, slug) + '#artigo', 'headline': p['title'], 'description': desc_seo,
             'image': [capa_abs] if capa_abs else None, 'datePublished': p['date'], 'dateModified': p.get('updated') or p['date'],
             'inLanguage': HTML_LANG[L], 'author': PESSOA, 'publisher': PESSOA, 'mainEntityOfPage': url_post(L, slug),
             'articleSection': cat, 'keywords': ', '.join(p.get('tags', [])), 'wordCount': palavras,
             'isPartOf': {'@id': url_indice(L) + '#blog'}},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': t['home'], 'item': SITE + HOME[L]},
                {'@type': 'ListItem', 'position': 2, 'name': t['blog'], 'item': url_indice(L)},
                {'@type': 'ListItem', 'position': 3, 'name': p['title'], 'item': url_post(L, slug)}]},
        ]})
    extra = (f'<meta property="article:published_time" content="{p["date"]}">'
             f'<meta property="article:modified_time" content="{p.get("updated") or p["date"]}">'
             f'<meta property="article:section" content="{e(cat)}">'
             + ''.join(f'<meta property="article:tag" content="{e(tg)}">' for tg in p.get('tags', []))
             + (f'<link rel="preload" as="image" href="{asset(L, capa)}" fetchpriority="high">' if capa else '') + dados)
    linha_atual = f' · {t["atualizado"]} <time datetime="{atualizado}">{data_fmt(L, atualizado)}</time>' if atualizado else ''
    palavras_titulo = ''.join(f'<span style="--i:{i}">{e(w)}</span> ' for i, w in enumerate(p['title'].split()))
    resumo = ''
    if p.get('summary'):
        resumo = f'<section class="bl-resumo" aria-labelledby="bl-resumo-t"><p id="bl-resumo-t" class="bl-resumo-t">{t["resumo"]}</p><ul>' + ''.join(f'<li>{e(s)}</li>' for s in p['summary']) + '</ul></section>'
    nota = f'<p class="bl-atualizacao">{e(p["updateNote"])}</p>' if p.get('updateNote') else ''
    indice = ''
    if len(toc) >= 3:
        indice = f'<nav class="bl-toc" aria-label="{t["indice"]}"><p>{t["indice"]}</p><ol>' + ''.join(f'<li><a href="#{i}">{e(x)}</a></li>' for i, x in toc) + '</ol></nav>'
    fontes = ''
    if p.get('sources'):
        fontes = f'<section class="bl-fontes"><h2>{t["fontes"]}</h2><ul>' + ''.join(f'<li>{e(s)}</li>' for s in p['sources']) + '</ul></section>'
    medium = f'<p class="bl-medium"><a href="{e(p["mediumUrl"])}" target="_blank" rel="noopener">{t["tambem_medium"]} {SETA_DIAG}</a></p>' if p.get('mediumUrl') and L == 'pt' else ''
    r = raiz(L)
    autor = f'''<aside class="bl-autor bl-revela">
  <img src="{r}assets/img/camilo.jpg" width="646" height="628" alt="Jhon Camilo Rios" loading="lazy" decoding="async">
  <div><p class="bl-autor-nome">Jhon Camilo Rios</p><p class="bl-autor-cargo">{t['autor_cargo']}</p><p>{t['autor_bio']}</p>
  <p class="bl-autor-links"><a href="{r}{CASES[L]}">{t['ver_cases']} {SETA}</a><a href="{SAME_AS[0]}" target="_blank" rel="noopener">LinkedIn {SETA_DIAG}</a></p></div>
</aside>'''
    mais = ''.join(cartao(L, x) for x in relacionados(L, p, posts))
    corpo = f'''<body class="bl-pagina bl-pagina--artigo">
<div class="bl-progresso" role="progressbar" aria-label="{t['progresso']}" aria-valuemin="0" aria-valuemax="100" data-bl-progresso><i></i></div>
{topo(L, links_idioma)}
<main id="conteudo" class="bl-miolo">
<article class="bl-artigo">
  <header class="bl-artigo-topo">
    <nav class="bl-trilha" aria-label="Breadcrumb"><a href="./">{t['blog']}</a><span aria-hidden="true">/</span><span>{cat}</span></nav>
    <h1 class="bl-cinetico bl-cinetico--palavras">{palavras_titulo}</h1>
    <p class="bl-lead">{e(p['description'])}</p>
    <p class="bl-artigo-meta"><img src="{r}assets/img/camilo.jpg" width="646" height="628" alt="" loading="lazy"><span><b>Jhon Camilo Rios</b><span><time datetime="{p['date']}">{data_fmt(L, p['date'])}</time> · {p['readMinutes']} {t['min']}{linha_atual}</span></span></p>
  </header>
  {f'<figure class="bl-capa"><img src="{asset(L, capa)}" srcset="{asset(L, re.sub(r"[.]webp$", "-800.webp", capa))} 800w, {asset(L, capa)} 1600w" sizes="(min-width: 1100px) 1080px, 100vw" width="1600" height="900" alt="" fetchpriority="high" decoding="async"></figure>' if capa else ''}
  <div class="bl-artigo-grade">
    {indice}
    <div class="bl-texto">
      {nota}{resumo}
      {corpo_html}
      {fontes}{medium}
      {autor}
    </div>
  </div>
</article>
<section class="bl-mais" aria-labelledby="bl-mais-t"><h2 id="bl-mais-t">{t['mais']}</h2><div class="bl-grade">{mais}</div><p class="bl-todos"><a class="bl-btn bl-btn--linha" href="./">{t['todos_artigos']} {SETA}</a></p></section>
{cta(L)}
</main>
'''
    return cabeca(L, titulo_seo, desc_seo, url_post(L, slug), alternates, 'article', capa_abs, extra) + corpo + rodape(L, links_idioma)


# ------------------------------------------------------------------ sitemap e robots
def sitemap(posts):
    hoje = date.today().isoformat()
    urls = []
    paginas = {'': 'index', 'pt': 'pt', 'es': 'es', 'work': 'work', 'trabalhos': 'trabalhos', 'proyectos': 'proyectos'}
    for limpo in paginas:
        urls.append((SITE + limpo, hoje, '1.0' if limpo in ('', 'pt', 'es') else '0.8'))
    for arq in sorted(RAIZ.glob('case-*.html')):
        if 'name="robots" content="noindex"' in arq.read_text(encoding='utf-8')[:600]:
            continue
        urls.append((SITE + arq.stem, hoje, '0.8'))
    for L in IDIOMAS:
        urls.append((url_indice(L), hoje, '0.8'))
        for slug, v in posts.items():
            if L in v:
                urls.append((url_post(L, slug), v[L].get('updated') or v[L]['date'], '0.7'))
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, m, pr in urls:
        xml.append(f'<url><loc>{u}</loc><lastmod>{m}</lastmod><priority>{pr}</priority></url>')
    xml.append('</urlset>')
    (RAIZ / 'sitemap.xml').write_text('\n'.join(xml) + '\n', encoding='utf-8')
    (RAIZ / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n', encoding='utf-8')
    return len(urls)


def montar():
    posts = carregar()
    n = 0
    for L in IDIOMAS:
        d = RAIZ / pasta(L)
        d.mkdir(parents=True, exist_ok=True)
        (d / 'index.html').write_text(pagina_indice(L, posts), encoding='utf-8')
        for slug, v in posts.items():
            if L in v:
                (d / f'{slug}.html').write_text(pagina_post(L, v[L], posts), encoding='utf-8')
                n += 1
    print(f'blog: {len(posts)} artigos, {n} páginas, sitemap com {sitemap(posts)} URLs')
    return posts


if __name__ == '__main__':
    montar()
