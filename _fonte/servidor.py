"""Servidor local do portfólio: igual ao GitHub Pages, abre /pt como pt.html.
Uso: python3 _fonte/servidor.py  (depois abra http://localhost:4179)"""
import http.server, os, socketserver

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class Pagina(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=RAIZ, **k)

    def translate_path(self, path):
        caminho = super().translate_path(path)
        if not os.path.exists(caminho) and os.path.exists(caminho + '.html'):
            return caminho + '.html'
        return caminho

# Uma linha de execução por pedido: o navegador pede CSS e fontes ao mesmo tempo.
socketserver.ThreadingTCPServer.allow_reuse_address = True
socketserver.ThreadingTCPServer.daemon_threads = True
with socketserver.ThreadingTCPServer(('127.0.0.1', 4179), Pagina) as s:
    print('http://localhost:4179')
    s.serve_forever()
