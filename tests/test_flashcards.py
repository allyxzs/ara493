import http.client
import json
import sys
import threading
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from flashcards.cli import main
from flashcards.core import (DATA_DEMO, Cartao, analisar_demo, cartoes_demo,
                             estatisticas, ler_baralho, revisar)
from flashcards.grafico import gerar_svg
from flashcards.report import relatorio_demo
from flashcards.server import criar_servidor
from flashcards.web import pagina

RAIZ = Path(__file__).resolve().parent.parent


class TestSM2(unittest.TestCase):
    def test_primeira_e_segunda_revisao(self):
        c = Cartao("x", "p", "r")
        c1 = revisar(c, 4, DATA_DEMO)
        self.assertEqual((c1.repeticoes, c1.intervalo), (1, 1))
        self.assertEqual(c1.vencimento, "2026-12-15")
        c2 = revisar(c1, 4, date(2026, 12, 15))
        self.assertEqual((c2.repeticoes, c2.intervalo), (2, 6))
        self.assertEqual(c2.vencimento, "2026-12-21")

    def test_intervalo_multiplica_pela_facilidade_antiga(self):
        c = cartoes_demo()[0]  # rep 3, EF 2.60, intervalo 16
        novo = revisar(c, 5, DATA_DEMO)
        self.assertEqual(novo.intervalo, 42)          # round(16 × 2,60)
        self.assertAlmostEqual(novo.facilidade, 2.70)  # ajuste depois
        self.assertEqual(novo.vencimento, "2027-01-25")

    def test_qualidade_4_mantem_facilidade(self):
        novo = revisar(cartoes_demo()[0], 4, DATA_DEMO)
        self.assertAlmostEqual(novo.facilidade, 2.60)

    def test_erro_reinicia_e_conta_lapso(self):
        novo = revisar(cartoes_demo()[0], 2, DATA_DEMO)
        self.assertEqual((novo.repeticoes, novo.intervalo, novo.lapsos), (0, 1, 1))
        self.assertAlmostEqual(novo.facilidade, 2.28)

    def test_erro_em_cartao_novo_nao_e_lapso(self):
        novo = revisar(Cartao("x", "p", "r"), 1, DATA_DEMO)
        self.assertEqual(novo.lapsos, 0)

    def test_facilidade_tem_piso(self):
        c = Cartao("x", "p", "r", facilidade=1.35, historico=[3])
        for _ in range(5):
            c = revisar(c, 0, DATA_DEMO)
        self.assertEqual(c.facilidade, 1.3)

    def test_qualidade_invalida(self):
        for q in (-1, 6, 3.5, "4", True):
            with self.assertRaises(ValueError):
                revisar(Cartao("x", "p", "r"), q, DATA_DEMO)

    def test_original_nao_muda(self):
        c = cartoes_demo()[0]
        revisar(c, 5, DATA_DEMO)
        self.assertEqual(c.historico, [5, 4, 5])


class TestDemoEEstatisticas(unittest.TestCase):
    def setUp(self):
        self.s = analisar_demo()["estatisticas"]

    def test_valores_ancora(self):
        s = self.s
        self.assertEqual(s["total"], 12)
        self.assertEqual((s["vencidos"], s["atrasados"], s["para_hoje"],
                          s["futuros"]), (8, 3, 5, 4))
        self.assertEqual((s["novos"], s["jovens"], s["maduros"]), (2, 8, 2))
        self.assertEqual((s["revisoes"], s["acertos"]), (35, 28))
        self.assertEqual(s["retencao"], 80.0)
        self.assertEqual(s["facilidade_media"], 2.51)
        self.assertEqual(s["lapsos"], 7)
        self.assertEqual(s["sanguessugas"], ["c10"])

    def test_retencao_por_baralho(self):
        b = self.s["baralhos"]
        self.assertEqual(b["Git"]["retencao"], 77.8)
        self.assertEqual(b["Python"]["retencao"], 87.5)
        self.assertEqual(b["HTTP"]["retencao"], 70.0)

    def test_fila_e_previsao(self):
        self.assertEqual(self.s["fila"],
                         ["c10", "c06", "c02", "c01", "c03", "c04", "c09", "c12"])
        self.assertEqual([d["cartoes"] for d in self.s["previsao_7d"]],
                         [8, 1, 1, 0, 0, 0, 1])

    def test_demo_deterministica_e_sem_hoje(self):
        self.assertEqual(relatorio_demo(), relatorio_demo())
        self.assertIn("2026-12-14", relatorio_demo())
        self.assertIn("retenção 80,0%", relatorio_demo())

    def test_baralho_vazio(self):
        s = estatisticas([], DATA_DEMO)
        self.assertEqual(s["total"], 0)
        self.assertIsNone(s["retencao"])


class TestBaralho(unittest.TestCase):
    def test_tsv_com_comentario(self):
        cartoes = ler_baralho("# oi\nP1\tR1\tGit\ta,b\nP2\tR2\n")
        self.assertEqual(len(cartoes), 2)
        self.assertEqual(cartoes[0].tags, ["a", "b"])
        self.assertEqual(cartoes[1].baralho, "geral")

    def test_json(self):
        cartoes = ler_baralho('[{"frente":"P","verso":"R","intervalo":30,'
                              '"historico":[5,4]}]')
        self.assertEqual(cartoes[0].intervalo, 30)

    def test_erros(self):
        for texto in ("", "sem-tab", '[{"frente":"P"}]', "[quebrado"):
            with self.assertRaises(ValueError):
                ler_baralho(texto)

    def test_exemplo_do_repo(self):
        texto = (RAIZ / "exemplo" / "baralho.tsv").read_text(encoding="utf-8")
        self.assertEqual(len(ler_baralho(texto)), 4)


class TestGraficoEPagina(unittest.TestCase):
    def test_grafico_bate_com_o_arquivo(self):
        salvo = (RAIZ / "assets" / "grafico.svg").read_text(encoding="utf-8")
        self.assertEqual(gerar_svg(), salvo)
        self.assertEqual(gerar_svg(), gerar_svg())

    def test_pagina_varal_offline(self):
        html = pagina()
        self.assertIn("pregadores", html)
        self.assertIn("Pendure hoje, lembre amanhã", html)
        self.assertNotIn("http://", html.replace("http://127.0.0.1:4930", ""))
        self.assertNotIn("https://", html)


class TestServidorECli(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.fio = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def pedir(self, metodo, rota, corpo=None):
        conexao = http.client.HTTPConnection("127.0.0.1", self.porta, timeout=5)
        dados = json.dumps(corpo).encode() if corpo is not None else None
        conexao.request(metodo, rota, body=dados,
                        headers={"Content-Type": "application/json"})
        resposta = conexao.getresponse()
        bruto = resposta.read()
        conexao.close()
        return resposta.status, bruto

    def test_get_200(self):
        codigo, bruto = self.pedir("GET", "/api/demo")
        self.assertEqual(codigo, 200)
        self.assertEqual(json.loads(bruto)["estatisticas"]["retencao"], 80.0)
        codigo, bruto = self.pedir("GET", "/")
        self.assertEqual(codigo, 200)
        self.assertIn("varal", bruto.decode("utf-8").lower())

    def test_post_revisar_200(self):
        codigo, bruto = self.pedir("POST", "/api/revisar", {
            "id": "c01", "repeticoes": 3, "facilidade": 2.6, "intervalo": 16,
            "historico": [5, 4, 5], "qualidade": 4, "data": "2026-12-14"})
        self.assertEqual(codigo, 200)
        cartao = json.loads(bruto)["cartao"]
        self.assertEqual((cartao["intervalo"], cartao["vencimento"]),
                         (42, "2027-01-25"))

    def test_post_analisar_200(self):
        codigo, bruto = self.pedir("POST", "/api/analisar",
                                   {"texto": "P\tR\tGit\n"})
        self.assertEqual(codigo, 200)
        self.assertEqual(json.loads(bruto)["estatisticas"]["total"], 1)

    def test_400_404_405(self):
        self.assertEqual(self.pedir("POST", "/api/revisar",
                                    {"qualidade": 9})[0], 400)
        self.assertEqual(self.pedir("POST", "/api/analisar", {})[0], 400)
        self.assertEqual(self.pedir("GET", "/nada")[0], 404)
        self.assertEqual(self.pedir("POST", "/api/demo", {})[0], 405)
        self.assertEqual(self.pedir("GET", "/api/revisar")[0], 405)
        self.assertEqual(self.pedir("DELETE", "/api/demo")[0], 405)

    def test_cli(self):
        self.assertEqual(main(["demo"]), 0)
        self.assertEqual(main(["demo", "--json"]), 0)
        self.assertEqual(main(["help"]), 0)
        self.assertEqual(main(["analise",
                               str(RAIZ / "exemplo" / "baralho.tsv")]), 0)
        self.assertEqual(main(["comando-que-nao-existe"]), 2)
        self.assertEqual(main(["analise"]), 2)


if __name__ == "__main__":
    unittest.main()