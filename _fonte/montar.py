#!/usr/bin/env python3
"""Monta o portfólio a partir de _fonte/pagina.html.

  python3 _fonte/montar.py

O que faz:
  1. Copia o CSS do clone (../lp-human-black/css) e troca os azuis pelo roxo da paleta do Camilo
     (só tons azulados mudam; cinzas e o lima ficam iguais).
  2. Lê _fonte/pagina.html e:
     - põe o atributo de escopo do Astro (data-astro-cid-*) em todas as tags dentro de
       <!--cid:xxxx--> … <!--/cid-->, porque o CSS do clone só vale com esse atributo;
     - repete o miolo do banner (<!--heroi--> … <!--/heroi-->) na camada clara, sem ids e sem foco;
     - troca {{svg:nome}} pelos ícones originais do clone e {{i:nome:classes}} pelos ícones próprios.
  3. Grava index.html na raiz do portfólio.

Depois de montar, dá para editar o index.html direto; rode o script de novo só se mexer em _fonte/pagina.html.
"""
import colorsys
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CLONE = RAIZ.parent / 'lp-human-black'
sys.path.insert(0, str(Path(__file__).resolve().parent))

# ------------------------------------------------------------------ 1. CSS recolorido
CSS = ['base', 'black', 'soul', 'monograma', 'inscricoes', 'inline']


def gira(r, g, b):
    """Leva tons azuis (matiz 170–235°) para o roxo da marca (≈ +40°)."""
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    grau = h * 360
    if s < 0.08 or not (165 <= grau <= 240):
        return None
    peso = 1.0
    if grau < 180:
        peso = (grau - 165) / 15
    elif grau > 228:
        peso = max(0.0, (240 - grau) / 12)
    grau = grau + 40 * peso
    s = min(1.0, s * (1 + 0.15 * peso))
    r2, g2, b2 = colorsys.hls_to_rgb((grau % 360) / 360, l, s)
    return round(r2 * 255), round(g2 * 255), round(b2 * 255)


def troca_hex(m):
    hx = m.group(1)
    if len(hx) in (3, 4):
        rgb = [int(c * 2, 16) for c in hx[:3]]
        alfa = hx[3] * 2 if len(hx) == 4 else ''
    else:
        rgb = [int(hx[i:i + 2], 16) for i in (0, 2, 4)]
        alfa = hx[6:8]
    novo = gira(*rgb)
    if not novo:
        return m.group(0)
    return '#' + ''.join(f'{c:02x}' for c in novo) + alfa


def troca_rgb(m):
    nums = [float(x) for x in re.split(r'[ ,]+', m.group(2).strip()) if x]
    novo = gira(*nums[:3])
    if not novo:
        return m.group(0)
    return f'{m.group(1)}({novo[0]} {novo[1]} {novo[2]}{m.group(3)})'


def recolorir(texto):
    texto = re.sub(r'#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b', troca_hex, texto)
    texto = re.sub(r'\b(rgba?)\(\s*([\d.]+[ ,]+[\d.]+[ ,]+[\d.]+)\s*((?:\s*[/,]\s*[\d.%]+)?)\)', troca_rgb, texto)
    return texto


def montar_css():
    for nome in CSS:
        texto = (CLONE / 'css' / f'{nome}.css').read_text(encoding='utf-8')
        if nome == 'black':
            # A Google Sans é de uso restrito: sai daqui e a página usa Bricolage + DM Sans (portfolio.css).
            texto = re.sub(r'@font-face\{font-family:Google Sans;[^}]*\}', '', texto)
        (RAIZ / 'css' / f'{nome}.css').write_text(recolorir(texto), encoding='utf-8')


# ------------------------------------------------------------------ 2. ícones
def svgs_do_clone():
    h = (CLONE / 'index.html').read_text(encoding='utf-8')
    h = re.sub(r' data-astro-cid-\w+(="true")?', '', h)
    todos = re.findall(r'<svg\b[^>]*>.*?</svg>', h, re.S)

    def primeiro(trecho):
        for s in todos:
            if trecho in s:
                return s
        raise SystemExit(f'svg não encontrado: {trecho}')

    return {
        'faq': primeiro('group-open:rotate-45'),
        'tileArrow': primeiro('plus-tile-arrow'),
        'fechar': primeiro('M4 4l8 8M12 4l-8 8'),
        'check': primeiro('class="ins-pricing-marcador"'),
    }


ICONES = {
    'seta': '<path d="M7 17 17 7"/><path d="M8 7h9v9"/>',
    'direita': '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>',
    'cresce': '<path d="m22 7-8.5 8.5-5-5L2 17"/><path d="M16 7h6v6"/>',
    'alvo': '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/>',
    'pagina': '<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M3 9h18"/><path d="M9 21V9"/>',
    'brilho': '<path d="M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z"/>',
    'ponteiro': '<path d="M12.586 12.586 19 19"/><path d="M3.688 3.037a.497.497 0 0 0-.651.651l6.5 15.999a.501.501 0 0 0 .947-.062l1.569-6.083a2 2 0 0 1 1.448-1.479l6.124-1.579a.5.5 0 0 0 .063-.947z"/>',
    'blocos': '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/>',
    'filme': '<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M7 3v18M17 3v18M3 7.5h4M3 12h18M3 16.5h4M17 7.5h4M17 16.5h4"/>',
    'raio': '<path d="M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z"/>',
    'calculadora': '<rect width="16" height="20" x="4" y="2" rx="2"/><path d="M8 6h8M16 14v4M16 10h.01M12 10h.01M8 10h.01M12 14h.01M8 14h.01M12 18h.01M8 18h.01"/>',
    'plugue': '<path d="M12 22v-5"/><path d="M9 8V2M15 8V2"/><path d="M18 8v5a4 4 0 0 1-4 4h-4a4 4 0 0 1-4-4V8Z"/>',
    'teste': '<path d="M10 2v7.31"/><path d="M14 9.3V1.99"/><path d="M8.5 2h7"/><path d="M14 9.3a6.5 6.5 0 1 1-4 0"/><path d="M5.52 16h12.96"/>',
    'email': '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
    'baixar': '<path d="M12 15V3"/><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/>',
    'mundo': '<circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20M2 12h20"/>',
    'pasta': '<path d="M16 20V4a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/><rect width="20" height="14" x="2" y="6" rx="2"/>',
    'pessoa': '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    'olho': '<path d="M2.06 12.35a1 1 0 0 1 0-.7 10.75 10.75 0 0 1 19.88 0 1 1 0 0 1 0 .7 10.75 10.75 0 0 1-19.88 0"/><circle cx="12" cy="12" r="3"/>',
    'calendario': '<rect width="18" height="18" x="3" y="4" rx="2"/><path d="M16 2v4M8 2v4M3 10h18M8 14h.01M12 14h.01M16 14h.01M8 18h.01M12 18h.01"/>',
    'busca': '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
    'pena': '<path d="M15.7 4.3a2.4 2.4 0 0 1 3.4 0l.6.6a2.4 2.4 0 0 1 0 3.4L9 19l-5 1 1-5Z"/><path d="m14 6 4 4"/>',
    'formas': '<path d="M8.3 10a.7.7 0 0 1-.6-1.1l3.7-6a.7.7 0 0 1 1.2 0l3.7 6a.7.7 0 0 1-.6 1.1z"/><rect x="3" y="14" width="7" height="7" rx="1"/><circle cx="17.5" cy="17.5" r="3.5"/>',
    'grafico': '<path d="M3 3v16a2 2 0 0 0 2 2h16"/><path d="M18 17V9M13 17V5M8 17v-3"/>',
    'codigo': '<path d="m16 18 6-6-6-6M8 6l-6 6 6 6"/>',
    'conversa': '<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/>',
    'camadas': '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>',
}


LOGO_PATHS = '<path d="M195.467 380.109C195.467 361.153 195.439 342.199 195.485 323.244C195.499 317.738 195.362 312.199 189.35 309.691C183.163 307.109 179.465 311.464 175.636 315.312C159.176 331.845 142.446 348.115 126.258 364.91C119.42 372.003 113.978 372.97 107.015 365.177C99.58 356.856 91.4972 349.077 83.3279 341.458C77.1416 335.689 76.2404 330.772 82.7671 324.429C99.8429 307.832 116.303 290.598 133.473 274.101C145.989 262.075 162.847 261.689 175.397 273.784C199.191 296.713 222.329 320.329 245.589 343.806C251.637 349.91 254.327 357.456 254.237 366.262C253.999 389.588 253.8 412.928 254.324 436.244C254.558 446.678 250.148 449.456 240.418 449.685C195.462 450.744 195.467 450.96 195.467 406.354C195.467 397.606 195.467 388.857 195.467 380.109Z" /><path d="M379.77 253.732C360.778 253.732 341.787 253.761 322.795 253.715C317.277 253.701 311.789 253.752 309.503 260.113C307.479 265.749 311.239 269.198 314.725 272.683C330.907 288.865 346.758 305.397 363.382 321.111C371.855 329.121 372.875 334.806 363.97 343.717C333.095 374.613 333.396 374.919 302.399 344.002C293.091 334.717 283.553 325.648 274.563 316.064C262.069 302.745 261.9 285.975 274.537 273.064C297.355 249.75 320.643 226.896 343.67 203.786C349.487 197.946 356.371 194.998 364.583 194.999C388.931 195.005 413.28 195.168 437.625 194.89C445.486 194.8 448.758 197.529 449.425 205.715C453.344 253.742 453.508 253.729 406.066 253.729C397.301 253.729 388.536 253.729 379.771 253.729L379.77 253.732Z" /><path d="M254.157 68.9416C254.161 87.4124 254.151 105.883 254.165 124.354C254.17 130.134 253.152 136.529 259.85 139.574C266.729 142.703 270.583 137.459 274.678 133.364C290.832 117.21 307.274 101.329 322.982 84.7531C330.446 76.877 335.658 77.2113 343.346 84.7257C375.54 116.194 375.744 115.99 344.311 147.382C335.368 156.313 326.574 165.401 317.417 174.106C303.321 187.504 287.016 188.036 273.396 174.771C250.067 152.052 227.262 128.793 204.246 105.751C198.491 99.9901 195.458 93.1155 195.477 84.8701C195.528 60.5656 195.712 36.2596 195.355 11.9596C195.226 3.16568 198.491 -0.332439 207.331 0.0246676C218.979 0.494224 230.671 0.436482 242.323 0.036827C251.1 -0.264054 254.469 3.24926 254.279 12.069C253.869 31.0169 254.153 49.98 254.156 68.9371L254.157 68.9416Z" /><path d="M69.8935 195.908C88.884 195.897 107.873 195.908 126.863 195.891C132.41 195.887 137.882 195.339 140.055 189.114C141.989 183.57 138.323 180.008 134.812 176.502C118.276 159.989 102.019 143.185 85.1321 127.039C77.5249 119.767 77.0326 114.582 84.7248 106.63C116.054 74.247 115.823 74.0175 147.338 105.368C156.313 114.296 165.549 122.984 174.149 132.261C187.827 147.018 187.846 163.303 173.828 177.648C151.71 200.281 129.115 222.449 106.745 244.834C100.214 251.37 92.528 254.484 83.1475 254.382C59.7775 254.13 36.4 254.026 13.0346 254.44C3.83491 254.602 -0.477722 251.82 0.0556579 241.968C0.660459 230.802 0.677177 219.553 0.0480617 208.39C-0.505073 198.587 3.71182 195.596 12.9282 195.794C31.9095 196.201 50.9046 195.917 69.895 195.906L69.8935 195.908Z" /><path d="M225.5 267.444C248.951 267.444 267.962 248.433 267.962 224.982C267.962 201.531 248.951 182.52 225.5 182.52C202.048 182.52 183.037 201.531 183.037 224.982C183.037 248.433 202.048 267.444 225.5 267.444Z" />'


def logo(m):
    classes = f' class="{m.group(1)}"' if m.group(1) else ''
    return f'<svg viewBox="0 0 451 450" fill="#6670FF" aria-hidden="true"{classes}>{LOGO_PATHS}</svg>'


def marca(m):
    classes = f' class="{m.group(1)}"' if m.group(1) else ''
    return ('<svg width="300" height="102" viewBox="0 0 300 102" fill="none" role="img" aria-label="Jhon Camilo Rios"' + classes + '>'
            '<g transform="translate(2 9) scale(.1867)" fill="#6670FF">' + LOGO_PATHS + '</g>'
            '<text x="112" y="71" font-family="Bricolage Grotesque, DM Sans, sans-serif" font-weight="700" font-size="62" '
            'letter-spacing="-2.4" fill="currentColor">Jhon</text></svg>')


def icone(m):
    nome, classes = m.group(1), m.group(2) or 'size-5 shrink-0'
    return (f'<svg viewBox="0 0 24 24" class="{classes}" fill="none" stroke="currentColor" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONES[nome]}</svg>')



# ------------------------------------------------------------------ listas geradas
# Logos em branco (o CSS do clone deixa tudo monocromático com filter: brightness(0) invert()).
EMPRESAS = [
    ('Binamik', 'assets/logos/empresas/binamik-white.png', 1067, 315),
    ('Bonitour Viagens', 'assets/logos/empresas/bonitour.png', 210, 88),
    ('Clint', 'assets/logos/empresas/clint.svg', 86, 26),
    ('E-Saúde Marketing', 'assets/logos/empresas/esaude.png', 408, 130),
    # secundários, depois dos principais
    ('Live Alagoas', 'assets/logos/empresas/live-alagoas.png', 197, 82),
    ('Embratur', 'assets/logos/empresas/embratur.webp', 700, 144),
    ('Sebrae', 'assets/logos/empresas/sebrae.webp', 600, 334),
    ('Brasil', 'assets/logos/empresas/brasil.webp', 600, 446),
    ('Blie Hotéis', 'assets/logos/empresas/blie.svg', 188, 40),
    ('Level AI', 'assets/logos/empresas/level.svg', 79, 32),
]


def logos(qual):
    itens = {'a': EMPRESAS, 'm1': EMPRESAS[::2], 'm2': EMPRESAS[1::2]}[qual]
    saida = []
    for nome, src, w, h in itens:
        largura = round(40 * w / h)
        saida.append(f'<li data-marca="{nome}" style="--brand-aspect:{w / h:.3f}" class="logo cr-logo">'
                     f'<img src="{src}" alt="{nome}" decoding="async" width="{largura}" height="40"></li>')
    return ''.join(saida)


GLIFO = '<img class="ins-palavras-estrela cr-glifo-logo" src="assets/img/logo.svg" alt="" width="451" height="450">'
# (palavra, modificadores) — "gelo" = lavanda, "acesa" = branca e cheia
FAIXAS_LARGO = [
    (False, [('Landing pages', ''), ('Calculators', 'gelo'), ('Diagnostics', ''), ('Design systems', 'gelo acesa'),
             ('Storybook', ''), ('AI prototypes', 'gelo acesa'), ('Wireframes', ''), ('Tokens', 'gelo'),
             ('Motion', ''), ('Dashboards', 'gelo')]),
    (True, [('A/B tests', 'gelo'), ('Funnels', ''), ('Hypotheses', 'gelo'), ('Ad creatives', ''),
            ('Storyboards', 'gelo'), ('UX writing', ''), ('Prototypes', 'gelo'), ('Conversion', 'acesa'),
            ('Journeys', 'gelo'), ('Video', '')]),
    (False, [('Webhooks', ''), ('CRM flows', 'gelo'), ('Automations', ''), ('Lead scoring', 'gelo acesa'),
             ('Email marketing', ''), ('Branding', 'gelo'), ('Interfaces', ''), ('Components', 'gelo'),
             ('Experiments', ''), ('Metrics', 'gelo')]),
]
FAIXAS_CELULAR = [
    (False, [('Landing pages', ''), ('Calculators', 'gelo'), ('Design systems', 'acesa'), ('Storybook', 'gelo'),
             ('Wireframes', ''), ('Tokens', 'gelo')]),
    (True, [('A/B tests', 'gelo'), ('Funnels', ''), ('Ad creatives', 'gelo'), ('Conversion', 'acesa'),
            ('Storyboards', 'gelo'), ('Video', '')]),
    (False, [('Diagnostics', ''), ('UX writing', 'gelo'), ('AI prototypes', 'acesa'), ('Motion', 'gelo'),
             ('Prototypes', ''), ('Journeys', 'gelo')]),
    (True, [('Interfaces', 'gelo'), ('Components', ''), ('Dashboards', 'gelo'), ('Automations', 'acesa'),
            ('Branding', 'gelo'), ('Metrics', '')]),
    (False, [('Webhooks', ''), ('CRM flows', 'gelo'), ('Lead scoring', ''), ('Email marketing', 'gelo'),
             ('Experiments', ''), ('Hypotheses', 'gelo')]),
]


def faixas(qual):
    fonte = FAIXAS_LARGO if qual == 'largo' else FAIXAS_CELULAR
    saida = []
    for volta, palavras in fonte:
        itens = []
        for palavra, mod in palavras * 2:
            classes = 'ins-palavra' + ''.join(f' ins-palavra-{m}' for m in mod.split())
            itens.append(f'<span class="{classes}">{palavra}</span>{GLIFO}')
        saida.append(f'<div class="ins-palavras-faixa{" ins-palavras-volta" if volta else ""}">'
                     f'<div class="ins-palavras-trilho">{"".join(itens)}</div></div>')
    return ''.join(saida)


# Universo: 29 capas, como no clone (a órbita foi calibrada para esse número).
# tom: 1 roxo vivo · 2 lima · 3 lavanda · 4 grafite · 5 pêssego · 6 branco
ORBITA = [
    ('CRO', 'Specialty', 2), ('Figma', 'Tool', 4), ('Growth Design', 'Specialty', 1), ('Storybook', 'Tool', 6),
    ('Landing Pages', 'Specialty', 3), ('Claude Code', 'Tool', 5), ('AI Products', 'Specialty', 1),
    ('A/B Testing', 'Method', 4), ('UX/UI', 'Specialty', 2), ('Framer', 'Tool', 6), ('Design Systems', 'Specialty', 3),
    ('Lovable', 'Tool', 4), ('Creative Strategy', 'Specialty', 5), ('Prototyping', 'Method', 1),
    ('Automation', 'Specialty', 2), ('Codex', 'Tool', 6), ('Webhooks', 'Method', 3), ('Cursor', 'Tool', 4),
    ('UX Writing', 'Method', 5), ('Make', 'Tool', 1), ('Prompt Engineering', 'Method', 2), ('Webflow', 'Tool', 6),
    ('Storyboards', 'Method', 3), ('ActiveCampaign', 'Tool', 4), ('Funnel Analytics', 'Method', 5),
    ('RD Station', 'Tool', 1), ('After Effects', 'Tool', 2), ('Premiere Pro', 'Tool', 6), ('Photoshop', 'Tool', 3),
]
# Ordem de empilhamento do clone (qual capa fica no topo da pilha antes de abrir).
RANK = [0, 1, 28, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27]


# Logos reais das ferramentas (Simple Icons e LobeHub, em assets/logos/ferramentas). Sem logo = só o nome.
LOGO_FERRAMENTA = {
    'Figma': 'figma', 'Storybook': 'storybook', 'Framer': 'framer', 'Claude Code': 'claude', 'Codex': 'openai',
    'Cursor': 'cursor', 'Make': 'make', 'Webflow': 'webflow', 'After Effects': 'adobeaftereffects',
    'Premiere Pro': 'adobepremierepro', 'Photoshop': 'adobephotoshop',
}


def svg_ferramenta(nome):
    arq = LOGO_FERRAMENTA.get(nome)
    if not arq:
        return ''
    svg = (RAIZ / 'assets' / 'logos' / 'ferramentas' / f'{arq}.svg').read_text(encoding='utf-8')
    miolo = re.sub(r'^.*?<svg[^>]*>|</svg>\s*$', '', svg, flags=re.S)
    miolo = re.sub(r'<title>.*?</title>', '', miolo)
    return f'<svg class="cr-capa-logo" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">{miolo}</svg>'


def orbita(_):
    itens = []
    for i, (nome, tipo, tom) in enumerate(ORBITA):
        longo = ' data-longo' if len(nome) > 12 else ''
        itens.append(
            f'<li class="course-flight" style="--course-index:{i};--course-depth:{i % 4 + 1};--course-stack-rank:{RANK[i]}">'
            f'<div class="course-float"><span class="course-tile">'
            f'<span class="course-tile-image cr-capa" data-tom="{tom}"{longo} aria-hidden="true"><i>{tipo}</i>{svg_ferramenta(nome)}<b>{nome}</b></span>'
            f'<span class="course-tile-caption">{nome}</span></span></div></li>')
    return ''.join(itens)


GERADORES = {'logos': logos, 'faixas': faixas, 'orbita': orbita}

# ------------------------------------------------------------------ 3. página
def com_escopo(m):
    cid, miolo = m.group(1), m.group(2)
    attr = f' data-astro-cid-{cid}'

    def tag(t):
        nome = t.group(1)
        if nome.lower() in ('path', 'circle', 'rect', 'g', 'line', 'polyline', 'polygon', 'defs', 'stop',
                            'lineargradient', 'radialgradient', 'ellipse', 'use', 'mask', 'clippath'):
            return t.group(0)
        resto = t.group(2)
        fecha = '/' if resto.endswith('/') else ''
        if fecha:
            resto = resto[:-1]
        return f'<{nome}{resto}{attr}{fecha}>'

    return re.sub(r'<([a-zA-Z][a-zA-Z0-9-]*)((?:\s[^<>]*?)?)>', tag, miolo)


def camada_clara(m):
    miolo = m.group(1)
    claro = re.sub(r'\sid="[^"]*"', '', miolo)
    claro = re.sub(r'\s(data-cr-toggle|data-cr-cursor|data-cr-medida)\b', '', claro)
    claro = re.sub(r'<a\b', '<a tabindex="-1"', claro)
    escuro = f'<div class="cr-camada cr-camada--escuro">{miolo}</div>'
    claro = f'<div class="cr-camada cr-camada--claro" aria-hidden="true" inert data-cr-claro>{claro}</div>'
    return escuro + claro


PAGINAS = {
    # página: (fonte, arquivo por idioma)
    'home': ('pagina.html', {'en': 'index.html', 'pt': 'pt.html', 'es': 'es.html'}),
    'work': ('trabalhos.html', {'en': 'work.html', 'pt': 'trabalhos.html', 'es': 'proyectos.html'}),
    'binamik': ('case-binamik.html', {'en': 'case-binamik.html', 'pt': 'case-binamik-pt.html', 'es': 'case-binamik-es.html'}),
    'whatsapp': ('case-whatsapp-next.html', {'en': 'case-whatsapp-next.html', 'pt': 'case-whatsapp-next-pt.html', 'es': 'case-whatsapp-next-es.html'}),
    'site': ('case-site.html', {'en': 'case-website.html', 'pt': 'case-site.html', 'es': 'case-sitio-web.html'}),
    'xpert': ('case-xpert.html', {'en': 'case-xpert.html', 'pt': 'case-xpert-pt.html', 'es': 'case-xpert-es.html'}),
    'scale': ('case-scale.html', {'en': 'case-scale.html', 'pt': 'case-scale-pt.html', 'es': 'case-scale-es.html'}),
    'criativos': ('case-criativos.html', {'en': 'case-creatives.html', 'pt': 'case-criativos.html', 'es': 'case-creativos.html'}),
}


LINKEDIN = '<path d="M20.45 20.45h-3.56v-5.57c0-1.33-.03-3.04-1.85-3.04-1.86 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28ZM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13ZM7.12 20.45H3.56V9h3.56v11.45ZM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0Z"/>'


def rede(m):
    nome = m.group(1)
    if nome == 'linkedin':
        miolo = LINKEDIN
    else:
        svg = (RAIZ / 'assets' / 'logos' / 'ferramentas' / f'{nome}.svg').read_text(encoding='utf-8')
        miolo = re.sub(r'<title>.*?</title>', '', re.sub(r'^.*?<svg[^>]*>|</svg>\s*$', '', svg, flags=re.S))
    return f'<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">{miolo}</svg>'


def ferramenta(m):
    nome = m.group(1)
    svg = svg_ferramenta(nome).replace('cr-capa-logo', 'cr-ferr-logo')
    return f'<li class="cr-ferr">{svg}{nome}</li>'


def preparar(fonte, capas):
    svgs = svgs_do_clone()
    fonte = re.sub(r'\{\{(logos|faixas|orbita):(\w+)\}\}', lambda m: GERADORES[m.group(1)](m.group(2)), fonte)
    fonte = re.sub(r'<!--/?mock(?::\w+)?-->', '', fonte)
    fonte = re.sub(r'\{\{capa:(\w+)\}\}', lambda m: capas[m.group(1)], fonte)
    fonte = re.sub(r'\{\{svg:(\w+)\}\}', lambda m: svgs[m.group(1)], fonte)
    fonte = re.sub(r'\{\{i:(\w+)(?::([^}]*))?\}\}', icone, fonte)
    fonte = re.sub(r'\{\{marca(?::([^}]*))?\}\}', marca, fonte)
    fonte = re.sub(r'\{\{logo(?::([^}]*))?\}\}', logo, fonte)
    fonte = re.sub(r'\{\{ferr:([^}]+)\}\}', ferramenta, fonte)
    fonte = re.sub(r'\{\{rede:(\w+)\}\}', rede, fonte)
    fonte = re.sub(r'<!--heroi-->(.*?)<!--/heroi-->', camada_clara, fonte, flags=re.S)
    fonte = re.sub(r'<!--cid:(\w+)-->(.*?)<!--/cid-->', com_escopo, fonte, flags=re.S)
    sobra = [x for x in re.findall(r'\{\{[^}]*\}\}|<!--/?(?:cid|heroi)', fonte)
             if x not in ('{{idiomas}}', '{{alternates}}', '{{og-imagem}}', '{{jsonld}}') and not x.startswith(('{{link:', '{{blog:', '{{artigo:'))]
    if sobra:
        raise SystemExit(f'marcadores sobrando: {sobra[:5]}')
    return fonte


def com_versao(html):
    # ?v=<hash> nos CSS/JS locais: o navegador baixa de novo quando o arquivo muda (evita cache velho).
    import hashlib

    def troca(m):
        arq = RAIZ / m.group(2)
        if not arq.exists():
            return m.group(0)
        h = hashlib.md5(arq.read_bytes()).hexdigest()[:8]
        return f'{m.group(1)}{m.group(2)}?v={h}"'
    return re.sub(r'((?:href|src)=")((?:css|js)/[\w.-]+\.(?:css|js))"', troca, html)



def sem_html(html):
    # Links limpos: "pt" em vez de "pt.html" e "./" em vez de "index.html".
    # O GitHub Pages entrega pt.html quando alguém abre /pt; no computador, use python3 _fonte/servidor.py.
    paginas = {a[:-5] for _, (_, arqs) in PAGINAS.items() for a in arqs.values()}
    def troca(m):
        nome, resto = m.group(2), m.group(3) or ''
        if nome not in paginas:
            return m.group(0)
        return f'{m.group(1)}{"./" if nome == "index" else nome}{resto}"'
    return re.sub(r'((?:href)=")([\w-]+)\.html(#[^"]*)?"', troca, html)

# ------------------------------------------------------------------ 3b. marcadores resolvidos depois da tradução
# {{artigo:slug}}: título do artigo do blog no idioma da página. {{og-imagem}} e {{jsonld}}: só na home.
CONTATOS = {
    'linkedin': 'https://www.linkedin.com/in/jhon-camilo-rios/',
    'behance': 'https://www.behance.net/CamiloRiosQuintero',
    'medium': 'https://medium.com/@jhoncamiloux',
}
DESCRICAO_PESSOA = {
    'en': 'Senior Product Designer for growth and AI, now at Clint in Florianópolis, Brazil. 10+ years in digital design: SaaS product design, design systems, conversion and AI-assisted prototyping.',
    'pt': 'Senior Product Designer de growth e IA, hoje na Clint, em Florianópolis. Mais de 10 anos em design digital: product design para SaaS, design systems, conversão e prototipação com IA.',
    'es': 'Senior Product Designer de growth e IA, hoy en Clint, en Florianópolis, Brasil. Más de 10 años en diseño digital: product design para SaaS, design systems, conversión y prototipado con IA.',
}


def titulo_artigo(slug, idioma):
    dados = RAIZ / '_fonte' / 'blog-dados'
    if idioma == 'pt':
        return next(a['title'] for a in json.loads((dados / 'pt.json').read_text(encoding='utf-8')) if a['slug'] == slug)
    return json.loads((dados / idioma / f'{slug}.json').read_text(encoding='utf-8'))['title']


def extras(html, idioma, pagina):
    from blog import SITE
    import html as h
    html = re.sub(r'\{\{artigo:([\w-]+)\}\}', lambda m: h.escape(titulo_artigo(m.group(1), idioma), quote=False), html)
    if pagina != 'home':
        return html
    imagem = f'{SITE}assets/img/og-home.jpg'
    og = (f'<meta property="og:image" content="{imagem}"><meta property="og:image:width" content="1200">'
          f'<meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">'
          f'<meta property="og:site_name" content="Jhon Camilo Rios">')
    url = SITE + PAGINAS['home'][1][idioma].replace('index.html', '').replace('.html', '')
    pessoa = {
        '@context': 'https://schema.org', '@type': 'ProfilePage', 'url': url, 'inLanguage': IDIOMAS[idioma]['lang'],
        'mainEntity': {
            '@type': 'Person', 'name': 'Jhon Camilo Rios', 'alternateName': 'Camilo Rios',
            'jobTitle': 'Senior Product Designer', 'description': DESCRICAO_PESSOA[idioma],
            'worksFor': {'@type': 'Organization', 'name': 'Clint', 'url': 'https://useclint.com'},
            'homeLocation': {'@type': 'Place', 'name': 'Florianópolis, Brazil'},
            'alumniOf': {'@type': 'CollegeOrUniversity', 'name': 'Universidad Tecnológica de Pereira'},
            'image': f'{SITE}assets/img/camilo.png', 'url': url, 'email': 'mailto:jhoncamiloux@gmail.com',
            'knowsAbout': ['Product design', 'Growth design', 'Conversion rate optimization', 'UX research', 'Design systems', 'AI products', 'AI-assisted prototyping', 'Creative strategy'],
            'sameAs': list(CONTATOS.values()),
        },
    }
    ld = '<script type="application/ld+json">' + json.dumps(pessoa, ensure_ascii=False) + '</script>'
    return html.replace('{{og-imagem}}', og).replace('{{jsonld}}', ld)


def montar_pagina():
    casa = (RAIZ / '_fonte' / 'pagina.html').read_text(encoding='utf-8') + (RAIZ / '_fonte' / 'capas.html').read_text(encoding='utf-8')
    # Capas da página de cases: as mesmas telas desenhadas dos itens do acordeão da home.
    capas = {k: v for k, v in re.findall(r'<!--mock:(\w+)-->(.*?)<!--/mock-->', casa, re.S)}
    for pagina, (arquivo_fonte, arquivos) in PAGINAS.items():
        fonte = preparar((RAIZ / '_fonte' / arquivo_fonte).read_text(encoding='utf-8'), capas)
        for idioma in IDIOMAS:
            html = sem_html(com_versao(extras(versao(fonte, idioma, pagina), idioma, pagina)))
            (RAIZ / arquivos[idioma]).write_text(html, encoding='utf-8')
            print(f"{arquivos[idioma]}: {len(html) // 1024} KB")


# ------------------------------------------------------------------ 4. idiomas
IDIOMAS = {
    'en': {'lang': 'en', 'locale': 'en_US', 'rotulo': 'EN', 'nome': 'English'},
    'pt': {'lang': 'pt-BR', 'locale': 'pt_BR', 'rotulo': 'PT', 'nome': 'Português'},
    'es': {'lang': 'es', 'locale': 'es_ES', 'rotulo': 'ES', 'nome': 'Español'},
}


BANDEIRAS = {
    # bandeiras simplificadas, recortadas em círculo pelo CSS
    'en': '<rect width="24" height="24" fill="#fff"/><g fill="#B22234"><rect y="0" width="24" height="1.85"/><rect y="3.7" width="24" height="1.85"/><rect y="7.4" width="24" height="1.85"/><rect y="11.1" width="24" height="1.85"/><rect y="14.8" width="24" height="1.85"/><rect y="18.5" width="24" height="1.85"/><rect y="22.2" width="24" height="1.8"/></g><rect width="11" height="12.95" fill="#3C3B6E"/><g fill="#fff"><circle cx="2.2" cy="2.2" r=".7"/><circle cx="5.5" cy="2.2" r=".7"/><circle cx="8.8" cy="2.2" r=".7"/><circle cx="3.85" cy="4.8" r=".7"/><circle cx="7.15" cy="4.8" r=".7"/><circle cx="2.2" cy="7.4" r=".7"/><circle cx="5.5" cy="7.4" r=".7"/><circle cx="8.8" cy="7.4" r=".7"/><circle cx="3.85" cy="10" r=".7"/><circle cx="7.15" cy="10" r=".7"/></g>',
    'pt': '<rect width="24" height="24" fill="#009B3A"/><path d="M12 4.2 22 12l-10 7.8L2 12Z" fill="#FEDF00"/><circle cx="12" cy="12" r="4.4" fill="#002776"/><path d="M7.8 11.1c2.8-.6 5.8-.2 8.3 1.2" stroke="#fff" stroke-width=".9" fill="none"/>',
    'es': '<rect width="24" height="12" fill="#FCD116"/><rect y="12" width="24" height="6" fill="#003893"/><rect y="18" width="24" height="6" fill="#CE1126"/>',
}


def seletor(atual, pagina):
    itens = []
    for k, d in IDIOMAS.items():
        corrente = ' aria-current="page"' if k == atual else ''
        itens.append(f'<a href="{PAGINAS[pagina][1][k]}" data-idioma="{k}" hreflang="{d["lang"]}" lang="{d["lang"]}" '
                     f'title="{d["nome"]}" aria-label="{d["nome"]}"{corrente}>'
                     f'<svg viewBox="0 0 24 24" aria-hidden="true">{BANDEIRAS[k]}</svg></a>')
    return f'<nav class="cr-idiomas" aria-label="Language">{"".join(itens)}</nav>'


def versao(fonte, idioma, pagina):
    import traducoes as T
    arquivos = PAGINAS[pagina][1]
    html = fonte.replace('{{idiomas}}', seletor(idioma, pagina))
    html = re.sub(r'\{\{blog:([\w-]+)\}\}', lambda m: {'en': 'blog/', 'pt': 'blog/pt/', 'es': 'blog/es/'}[idioma] + m.group(1), html)
    html = re.sub(r'\{\{link:(\w+)\}\}', lambda m: ({'en': 'blog/', 'pt': 'blog/pt/', 'es': 'blog/es/'}[idioma] if m.group(1) == 'blog' else PAGINAS[m.group(1)][1][idioma]), html)
    html = html.replace('{{alternates}}', ''.join(
        f'<link rel="alternate" hreflang="{IDIOMAS[k]["lang"]}" href="{arquivos[k]}">' for k in IDIOMAS)
        + f'<link rel="alternate" hreflang="x-default" href="{arquivos["en"]}">'
        + f'<meta property="og:locale" content="{IDIOMAS[idioma]["locale"]}">')
    html = html.replace('<html lang="en">', f'<html lang="{IDIOMAS[idioma]["lang"]}">', 1)
    if idioma == 'en':
        return html
    dic = {'pt': T.PT, 'es': T.ES}[idioma]
    for de, para in T.FRAGMENTOS.get(idioma, {}).items():
        html = html.replace(de, para)
    faltando = set()

    def texto(m):
        bruto = m.group(1)
        miolo = bruto.strip()
        if not miolo or not re.search(r'[A-Za-z]', miolo) or miolo.startswith('{{'):
            return m.group(0)
        if miolo in dic:
            return '>' + bruto.replace(miolo, dic[miolo]) + '<'
        if miolo not in T.IGUAIS:
            faltando.add(miolo)
        return m.group(0)

    partes = re.split(r'(<(?:script|style|pre)\b.*?</(?:script|style|pre)>)', html, flags=re.S)
    for i in range(0, len(partes), 2):
        partes[i] = re.sub(r'>([^<>]+)<', texto, partes[i])
        partes[i] = re.sub(r'(\s(?:aria-label|alt|content)=")([^"]+)(")',
                           lambda m: m.group(1) + dic.get('@' + m.group(2), m.group(2)) + m.group(3), partes[i])
    html = ''.join(partes)
    if faltando:
        print(f'[{pagina}/{idioma}] sem tradução ({len(faltando)}):', ' || '.join(sorted(faltando)))
    return html


# Cases que viraram artigos do blog (12/2026). Os endereços antigos levam ao artigo, sem entrar no sitemap.
VIRARAM_ARTIGO = {
    'estudio-de-video-com-ia-numa-conversa': ('AI video studio', {'en': 'case-studio.html', 'pt': 'case-estudio.html', 'es': 'case-estudio-es.html'}),
    'lancamento-agentes-de-ia-uma-ideia-em-todo-lugar': ('AI agents launch', {'en': 'case-launch.html', 'pt': 'case-lancamento.html', 'es': 'case-lanzamiento.html'}),
    'ferramentas-que-respondem-antes-de-pedir': ('Interactive tools', {'en': 'case-tools.html', 'pt': 'case-ferramentas.html', 'es': 'case-herramientas.html'}),
}
PASTA_BLOG = {'en': 'blog/', 'pt': 'blog/pt/', 'es': 'blog/es/'}


def redirecionar_artigos():
    for slug, (nome, arquivos) in VIRARAM_ARTIGO.items():
        for idioma, arquivo in arquivos.items():
            alvo = PASTA_BLOG[idioma] + slug
            (RAIZ / arquivo).write_text(
                f'<!doctype html><html lang="{IDIOMAS[idioma]["lang"]}"><head><meta charset="utf-8">'
                f'<title>{nome} · Jhon Camilo Rios</title><meta name="robots" content="noindex">'
                f'<link rel="canonical" href="{alvo}"><meta http-equiv="refresh" content="0; url={alvo}"></head>'
                f'<body><p><a href="{alvo}">{alvo}</a></p></body></html>\n', encoding='utf-8')


# ------------------------------------------------------------------ llms.txt (resumo para IAs, gerado a cada build)
def llms():
    from blog import SITE
    dados = RAIZ / '_fonte' / 'blog-dados'
    pt = sorted(json.loads((dados / 'pt.json').read_text(encoding='utf-8')), key=lambda a: a['date'], reverse=True)
    url = lambda pagina: SITE + PAGINAS[pagina][1]['en'].replace('.html', '')
    artigos = []
    for a in pt:
        en = dados / 'en' / f"{a['slug']}.json"
        titulo = json.loads(en.read_text(encoding='utf-8'))['title'] if en.exists() else a['title']
        artigos.append(f"- [{titulo}]({SITE}blog/{a['slug']}): {a['date'][:7]}")
    texto = f"""# Jhon Camilo Rios

> Senior Product Designer for growth and AI, now Growth Designer at Clint (a sales CRM with AI agents) in Florianópolis, Brazil. 10+ years in digital design: SaaS product design, UX research, design systems, conversion (CRO), AI-assisted prototyping and creative strategy. The portfolio is in English, Portuguese ({SITE}pt) and Spanish ({SITE}es).

Every number below comes from the case pages, with its period and source.

## Case studies
- [Binamik Xpert and Orb]({url('binamik')}): an AI itinerary for a tourism e-commerce in Bonito, Brazil, that rearranges itself and warns before a booking mistake, plus the SaaS behind it. +22% online sales at Bonitour, the first agency on the platform, and -30% post-sale problems in the 3 months after launch, compared with the 3 months before; -46% task time on the availability map, tested with 8 agents.
- [The new useclint.com]({url('site')}): selling AI agents to small business owners who distrust AI. 18 pages researched, designed and built by one designer. 28,467 clicks on the free trial (Sep–Dec 2026) and 3,514 sign-ups started (Oct–Dec 2026), Google Analytics.
- [WhatsApp Next]({url('whatsapp')}): Meta's per-message billing on WhatsApp left people who sell on WhatsApp with questions. After a live on the topic, two signals showed the interest was bigger than one event: the questions kept coming, and in Meta Ads the WhatsApp creatives converted best. So the project became a blog that answers one question per article and ends in the 7-day free trial. Leads at R$ 8, against R$ 98 in other channels at the time; the article on the Click to WhatsApp free window turned 625 of its 2,462 readers into leads (25.4%) from September 12 to December 10, 2026, against 7.3% for a downloadable rich material; 1,954 clicks to the free trial from September to November 2026 (475 in September, 1,475 in October), measured in Google Analytics.
- [Design Systems for Growth]({url('scale')}): tokens in 4 layers and 41 components in Storybook, with usage notes that AI tools read. One library for four landing pages.
- [Creative strategy meets performance]({url('criativos')}): Meta Ads creatives judged by the signed contract. R$ 687k in contracts linked to the Frankenstein creative (July 2025 to November 2026), with a return 1.4x the account average. In November 2026 the VD333 creative brought 88 of the 179 bookings with an identified creative (49%), at R$ 144 each, on 34% of the spend.
- [All case studies]({url('work')})

## Articles (English; Portuguese at {SITE}blog/pt/, Spanish at {SITE}blog/es/)
{chr(10).join(artigos)}

## Contact
- Email: jhoncamiloux@gmail.com
- LinkedIn: {CONTATOS['linkedin']}
- Behance: {CONTATOS['behance']}
- Medium: {CONTATOS['medium']}
"""
    (RAIZ / 'llms.txt').write_text(texto, encoding='utf-8')
    print(f'llms.txt: {len(artigos)} artigos')


if __name__ == '__main__':
    redirecionar_artigos()
    montar_css()
    montar_pagina()
    import blog
    blog.montar()
    llms()
