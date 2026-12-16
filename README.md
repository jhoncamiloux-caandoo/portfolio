# Portfólio · Camilo Rios (Senior Product Designer de Growth)

Portfólio em inglês montado sobre o clone `../lp-human-black`: mesmo CSS, mesmas animações e interações, com a sua copy, a sua paleta (roxo #622FFD, lavanda, lima #AAFE60) e a sua tipografia (Bricolage Grotesque nos títulos, DM Sans no resto). HTML, CSS e JS puros, sem build.

## Rodar

```bash
python3 _fonte/servidor.py
```

Depois abra http://localhost:4179

## Idiomas

Duas páginas, cada uma em três idiomas: a home (`index.html`, `pt.html`, `es.html`) e a página de cases com filtros (`work.html`, `trabalhos.html`, `proyectos.html`). O seletor EN · PT · ES fica no topo e no rodapé. A escolha fica salva no navegador; na primeira visita ao `index.html`, quem tem o navegador em português ou espanhol vai direto para a versão no seu idioma (`?lang=en` força o inglês).

As traduções ficam em `_fonte/traducoes.py`. Para mudar um texto nas três línguas: edite `_fonte/pagina.html` (inglês) e `_fonte/traducoes.py` (PT e ES) e rode `python3 _fonte/montar.py`; o script avisa no terminal qualquer trecho que ficou sem tradução. Editar um idioma direto no HTML funciona, mas o próximo `montar.py` sobrescreve.

## O que tem na página

| Seção | Veio de (no clone) | Conteúdo |
|---|---|---|
| Banner gr◐wth | novo, a partir do `_trabalho/animado.html` | toggle liga/desliga sozinho a cada 10 s e abre a versão clara num círculo; clicar no toggle troca na hora |
| Teams I've designed with | faixa de logos | Clint, E-Saúde, Binamik, Bonitour, Blie Hotéis, Telemark (em texto) |
| Design, growth and technology + Selected work | manifesto + acordeão das formações | 5 projetos, cada um com "View case" (modal) |
| What I design and build | faixas de palavras | entregas |
| Results | masterclass | 83/147 agendamentos, R$ 430 → R$ 209, 41+ componentes |
| Specialties & tools | universo de cursos (pilha que abre e orbita) | 29 especialidades, métodos e ferramentas |
| What I do | bento | os 4 serviços |
| About me | professores | foto, texto, 4 números |
| How I work | ecossistema (tela fixa) | 6 passos, do problema à análise |
| Experience | perguntas frequentes | cargos e formação |
| Let's work together | ficha de preço | contato e o que dá para fazer junto |
| Fechamento + barra fixa | horizonte + barra de compra | chamada final e "Get in touch" sempre à mão |

## Cases

A home mostra o resumo de cada projeto no acordeão; "View case" e "See all case studies" levam para a página de cases, com filtros (Growth & CRO, AI products, Design systems, Creative strategy, Product design) e cada case completo: contexto, desafio, papel, o que foi feito, resultados e ferramentas. O filtro fica no endereço (`work.html#filtro=ia`) e `#case-ds` abre direto num case. O texto dos cases está em `_fonte/trabalhos.html`; revise os detalhes do processo, porque partes foram escritas a partir do CV.

## Logos

- Empresas (`assets/logos/empresas`): Binamik, Bonitour e E-Saúde vieram dos sites oficiais; Clint, da `lp-clint-vendas`.
- Ferramentas (`assets/logos/ferramentas`): Simple Icons e LobeHub (Cursor). Lovable, ActiveCampaign e RD Station não têm logo nessas bibliotecas e aparecem só com o nome; para incluir, salve o SVG com o nome do arquivo e adicione em `LOGO_FERRAMENTA` no `montar.py`.

## Onde mexer

| O quê | Onde |
|---|---|
| E-mail, LinkedIn, CV, portfólio antigo | `js/config.js` (link vazio = botão escondido) |
| Textos | `_fonte/pagina.html` (inglês) e `_fonte/traducoes.py` (PT/ES), depois `python3 _fonte/montar.py` |
| Cores, fontes, banner, telas dos projetos | `css/portfolio.css` |
| Animação do toggle | `js/heroi.js` |
| Interações do clone | `js/main.js`, `js/universo.js` |

`_fonte/montar.py` gera o `index.html`: põe os atributos de escopo que o CSS do clone exige (`data-astro-cid-*`), repete o banner na camada clara, insere os ícones e recolore o CSS do clone de azul para roxo. Ele grava `index.html`, `pt.html` e `es.html`; edições feitas direto nesses arquivos se perdem na próxima montagem.

## Antes de publicar

- **Imagens dos projetos**: as telas dos 5 projetos são desenhadas em CSS (`.cr-mock` no `index.html`). Troque por prints ou vídeos reais quando tiver; cada modal tem uma nota "To show here" com o que mostrar.
- **Data de início na Clint**: está "2024 — Now" (no CV estava "a confirmar").
- **LinkedIn e CV**: preencha em `js/config.js`.
- **Inglês básico**: aparece em Contact e em About (os 3 idiomas). Tire se preferir não mostrar.
- O CSS de base ainda é o do clone da Human (estrutura e animações). Nenhum texto, logo, foto ou fonte da Human aparece na página.
