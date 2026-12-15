"""Servidor local do varal: só 127.0.0.1:4930, API JSON 200/400/404/405."""
from __future__ import annotations

import json
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import (DATA_DEMO, Cartao, analisar_demo, estatisticas,
                   ler_baralho, revisar)
from .web import pagina

HOST, PORTA = "127.0.0.1", 4930
_ROTAS_GET = {"/", "/api/demo", "/api/saude"}
_ROTAS_POST = {"/api/revisar", "/api/analisar"}


class Manipulador(BaseHTTPRequestHandler):
    server_version = "ARA493/1.0"

    def log_message(self, *args):  # silêncio: ferramenta pessoal
        pass

    def _json(self, codigo: int, objeto: dict) -> None:
        corpo = json.dumps(objeto, ensure_ascii=False).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def _erro(self, codigo: int, mensagem: str) -> None:
        self._json(codigo, {"erro": mensagem})

    def _corpo_json(self) -> dict:
        tamanho = int(self.headers.get("Content-Length") or 0)
        if tamanho <= 0 or tamanho > 1_000_000:
            raise ValueError("corpo JSON ausente ou grande demais")
        dados = json.loads(self.rfile.read(tamanho).decode("utf-8"))
        if not isinstance(dados, dict):
            raise ValueError("o corpo deve ser um objeto JSON")
        return dados

    def do_GET(self):
        rota = self.path.split("?", 1)[0]
        if rota in _ROTAS_POST:
            return self._erro(405, f"{rota} só aceita POST")
        if rota == "/":
            corpo = pagina().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)
        elif rota == "/api/demo":
            self._json(200, analisar_demo())
        elif rota == "/api/saude":
            self._json(200, {"ok": True, "agente": 493, "porta": PORTA})
        else:
            self._erro(404, f"rota não encontrada: {rota}")

    def do_POST(self):
        rota = self.path.split("?", 1)[0]
        if rota in _ROTAS_GET:
            return self._erro(405, f"{rota} só aceita GET")
        if rota not in _ROTAS_POST:
            return self._erro(404, f"rota não encontrada: {rota}")
        try:
            dados = self._corpo_json()
            if rota == "/api/revisar":
                cartao = Cartao(
                    id=str(dados.get("id", "c01")),
                    frente=str(dados.get("frente", "")),
                    verso=str(dados.get("verso", "")),
                    baralho=str(dados.get("baralho", "geral")),
                    repeticoes=int(dados.get("repeticoes", 0)),
                    facilidade=float(dados.get("facilidade", 2.5)),
                    intervalo=int(dados.get("intervalo", 0)),
                    vencimento=str(dados.get("vencimento", "")),
                    lapsos=int(dados.get("lapsos", 0)),
                    historico=[int(q) for q in dados.get("historico", [])],
                )
                if "qualidade" not in dados:
                    raise ValueError("falta o campo qualidade (0 a 5)")
                em = date.fromisoformat(str(dados.get("data", DATA_DEMO.isoformat())))
                novo = revisar(cartao, dados["qualidade"], em)
                self._json(200, {"cartao": novo.para_dict()})
            else:  # /api/analisar
                texto = dados.get("texto")
                if not isinstance(texto, str) or not texto.strip():
                    raise ValueError("falta o campo texto com o baralho TSV/JSON")
                cartoes = ler_baralho(texto)
                ref = date.fromisoformat(str(dados.get("data", DATA_DEMO.isoformat())))
                self._json(200, {
                    "cartoes": [c.para_dict() for c in cartoes],
                    "estatisticas": estatisticas(cartoes, ref),
                })
        except (ValueError, TypeError, json.JSONDecodeError) as exc:
            self._erro(400, str(exc))

    def _metodo_nao_permitido(self):
        self._erro(405, f"método {self.command} não permitido")

    do_PUT = do_DELETE = do_PATCH = _metodo_nao_permitido


def criar_servidor(porta: int = PORTA) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((HOST, porta), Manipulador)


def servir(porta: int = PORTA) -> None:
    servidor = criar_servidor(porta)
    print(f"ARA 493 Flashcards no varal: http://{HOST}:{porta} (Ctrl+C para recolher)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nVaral recolhido.")
    finally:
        servidor.server_close()
