import json
import os
import sys
import threading
import unittest
import urllib.request
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from habitos_estudo.core import (
    ErroEstudo, analisar_rotina, constancia, executar_demo, grafico_svg,
    texto_demo, validar_blocos,
)
from habitos_estudo.server import criar_servidor

SEGUNDA = date(2026, 12, 14)


class TestRotina(unittest.TestCase):
    def test_carga_e_dias(self):
        blocos = validar_blocos({"blocos": [
            {"dia": "seg", "materia": "Matemática", "inicio": "19:00", "duracaoMin": 60},
            {"dia": "qua", "materia": "Matemática", "inicio": "19:00", "duracaoMin": 30},
            {"dia": "qua", "materia": "Inglês", "inicio": "20:00", "duracaoMin": 45},
        ]})
        r = analisar_rotina(blocos, SEGUNDA)
        self.assertEqual(r["cargaSemanalMin"], 135)
        self.assertEqual(r["cargaPorMateria"][0], {"materia": "Matemática", "minutos": 90})
        self.assertEqual(r["diasLivres"], ["ter", "qui", "sex", "sab", "dom"])
        self.assertEqual(r["conflitos"], [])

    def test_conflito_detectado(self):
        blocos = validar_blocos({"blocos": [
            {"dia": "seg", "materia": "A", "inicio": "19:00", "duracaoMin": 60},
            {"dia": "seg", "materia": "B", "inicio": "19:30", "duracaoMin": 60},
        ]})
        r = analisar_rotina(blocos, SEGUNDA)
        self.assertEqual(len(r["conflitos"]), 1)

    def test_revisoes_espacadas(self):
        blocos = validar_blocos({"blocos": [
            {"dia": "seg", "materia": "Matemática", "inicio": "19:00", "duracaoMin": 60},
        ]})
        r = analisar_rotina(blocos, SEGUNDA)
        datas = [rev["revisao"] for rev in r["revisoes"]]
        self.assertEqual(datas, ["2026-12-15", "2026-12-17", "2026-12-21",
                                 "2026-12-28", "2027-01-13"])

    def test_validacoes(self):
        with self.assertRaises(ErroEstudo):
            validar_blocos({"blocos": []})
        with self.assertRaises(ErroEstudo):
            validar_blocos({"blocos": [
                {"dia": "xyz", "materia": "A", "inicio": "19:00", "duracaoMin": 30}]})
        with self.assertRaises(ErroEstudo):
            validar_blocos({"blocos": [
                {"dia": "seg", "materia": "A", "inicio": "25:00", "duracaoMin": 30}]})


class TestConstancia(unittest.TestCase):
    def test_sequencias_e_grade(self):
        registros = ["2026-12-10", "2026-12-11", "2026-12-12",
                      "2026-12-14", "2026-12-15", "2026-12-16"]
        c = constancia(registros, date(2026, 12, 16))
        self.assertEqual(c["sequenciaAtual"], 3)
        self.assertEqual(c["melhorSequencia"], 3)
        self.assertEqual(len(c["grade"]), 7)
        self.assertTrue(all(len(linha) == 5 for linha in c["grade"]))

    def test_sem_registros(self):
        c = constancia([], date(2026, 12, 16))
        self.assertEqual(c["sequenciaAtual"], 0)
        self.assertEqual(c["diasNaJanela"], 0)


class TestDemoGrafico(unittest.TestCase):
    def test_demo_deterministica(self):
        self.assertEqual(texto_demo(), texto_demo())
        d = executar_demo()
        self.assertEqual(d["rotina"]["cargaSemanalMin"], 485)
        self.assertEqual(d["constancia"]["sequenciaAtual"], 3)

    def test_grafico_deterministico(self):
        svg = grafico_svg()
        self.assertEqual(svg, grafico_svg())
        self.assertIn("#22d3ee", svg)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{caminho}") as r:
            return r.status, r.read().decode("utf-8")

    def test_health_demo_pagina(self):
        _, corpo = self._get("/api/health")
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara130", "porta": 1300})
        _, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["rotina"]["totalBlocos"], 8)
        _, pagina = self._get("/")
        self.assertIn("Hábitos de Estudo", pagina)
        self.assertIn("grade", pagina)

    def test_post_planejar(self):
        dados = json.dumps({"dataInicio": "2026-12-14", "blocos": [
            {"dia": "ter", "materia": "História", "inicio": "19:00", "duracaoMin": 50},
        ]}).encode()
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/planejar", data=dados,
            headers={"content-type": "application/json"})
        with urllib.request.urlopen(req) as r:
            resultado = json.loads(r.read())
        self.assertTrue(resultado["ok"])
        self.assertEqual(resultado["rotina"]["revisoes"][0]["revisao"], "2026-12-16")

    def test_post_invalido_400(self):
        dados = json.dumps({"blocos": []}).encode()
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/planejar", data=dados,
            headers={"content-type": "application/json"})
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
