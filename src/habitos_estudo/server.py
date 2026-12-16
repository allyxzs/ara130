"""Servidor HTTP local do ARA 130, só em 127.0.0.1:1300."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import (
    DATA_REFERENCIA, ErroEstudo, _data, analisar_rotina, constancia,
    executar_demo, validar_blocos,
)
from .web import pagina_html

PORTA_PADRAO = 1300
LIMITE_CORPO = 1024 * 1024


class Manipulador(BaseHTTPRequestHandler):
    def log_message(self, *args):  # silêncio no terminal
        pass

    def _json(self, status, dados):
        corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("content-type", "application/json; charset=utf-8")
        self.send_header("content-length", str(len(corpo)))
        self.send_header("cache-control", "no-store")
        self.end_headers()
        self.wfile.write(corpo)

    def _ler_json(self):
        tamanho = int(self.headers.get("content-length") or 0)
        if tamanho > LIMITE_CORPO:
            raise ErroEstudo("corpo da requisição grande demais")
        bruto = self.rfile.read(tamanho) if tamanho else b"{}"
        try:
            return json.loads(bruto.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            raise ErroEstudo("corpo não é JSON válido")

    def do_GET(self):
        if self.path == "/":
            corpo = pagina_html().encode("utf-8")
            self.send_response(200)
            self.send_header("content-type", "text/html; charset=utf-8")
            self.send_header("content-length", str(len(corpo)))
            self.send_header("cache-control", "no-store")
            self.end_headers()
            self.wfile.write(corpo)
        elif self.path == "/api/health":
            self._json(200, {"ok": True, "agente": "ara130", "porta": PORTA_PADRAO})
        elif self.path == "/api/demo":
            self._json(200, {"ok": True, **executar_demo()})
        else:
            self._json(404, {"ok": False, "erro": "rota não encontrada"})

    def do_POST(self):
        try:
            dados = self._ler_json()
            if self.path == "/api/planejar":
                blocos = validar_blocos(dados)
                rotina = analisar_rotina(
                    blocos, _data(dados.get("dataInicio"), DATA_REFERENCIA))
                self._json(200, {"ok": True, "rotina": rotina})
            elif self.path == "/api/constancia":
                resultado = constancia(
                    dados.get("registros", []),
                    _data(dados.get("referencia"), DATA_REFERENCIA),
                )
                self._json(200, {"ok": True, "constancia": resultado})
            else:
                self._json(404, {"ok": False, "erro": "rota não encontrada"})
        except ErroEstudo as e:
            self._json(400, {"ok": False, "erro": str(e)})


def criar_servidor(porta=PORTA_PADRAO):
    return ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)


def servir(porta=PORTA_PADRAO):
    servidor = criar_servidor(porta)
    print(f"ARA 130 · Hábitos de Estudo em http://127.0.0.1:{porta} "
          "(só local, Ctrl+C para sair)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
