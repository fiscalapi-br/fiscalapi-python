"""Triagem IBS/CBS do produtor rural: corpo da requisição e regras de nova tentativa (HTTP simulado, sem rede)."""
from __future__ import annotations

import io
import json
import unittest
import urllib.error
from datetime import date
from decimal import Decimal
from email.message import Message
from unittest import mock

from fiscalapi_br import FiscalAPI, RateLimitError, ServerError
from fiscalapi_br.types import DeclaracaoProdutor, TriagemProdutorResponse  # noqa: F401  (tipos exportados)

# CPF fictício com dígito verificador válido.
CPF = "529.982.247-25"
BASE = "https://api.exemplo"
ROTA = "/api/triagem-ibs-cbs-produtor"


class _Resposta:
    def __init__(self, corpo: bytes):
        self._corpo = corpo

    def read(self):
        return self._corpo

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def erro(status, title):
    return (status, {"type": "about:blank", "title": title, "status": status, "detail": "x"})


class TriagemTest(unittest.TestCase):
    def setUp(self):
        self.api = FiscalAPI("fapi_teste", base_url=BASE, max_retries=3)
        self.chamadas = []
        self.respostas = []

        def urlopen(req, timeout=None):
            self.chamadas.append((req.get_method(), req.full_url, req.data, dict(req.header_items())))
            status, dados = self.respostas.pop(0) if self.respostas else (200, {})
            raw = json.dumps(dados).encode()
            if status >= 400:
                hdrs = Message()
                hdrs["Retry-After"] = "0"
                raise urllib.error.HTTPError(req.full_url, status, "erro", hdrs, io.BytesIO(raw))
            return _Resposta(raw)

        patcher = mock.patch("urllib.request.urlopen", urlopen)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_post_com_cpf_so_no_corpo(self):
        self.respostas = [(200, {"nivel": 4, "nivel_codigo": "sem_indicios_suficientes"})]
        r = self.api.triagem_ibs_cbs_produtor(CPF, finalidade="compra_de_produtor", nome=" Produtor Exemplo ")
        self.assertEqual(r["nivel"], 4)
        metodo, url, corpo, headers = self.chamadas[0]
        self.assertEqual(metodo, "POST")
        self.assertEqual(url, BASE + ROTA)
        self.assertEqual(headers["Content-type"], "application/json")
        self.assertEqual(headers["X-api-key"], "fapi_teste")
        self.assertEqual(
            json.loads(corpo), {"cpf": "52998224725", "finalidade": "compra_de_produtor", "nome": "Produtor Exemplo"}
        )

    def test_declaracao_com_data_e_decimal(self):
        declaracao: DeclaracaoProdutor = {
            "modelo_versao": "v1",
            "data": date(2026, 12, 10),
            "ano": 2027,
            "optou": False,
            "receita_2024_acima_do_limite": False,
            "acumulado_ano": Decimal("120000.00"),
            "integracao": False,
            "tem_cnpj_pf": False,
        }
        self.api.triagem_ibs_cbs_produtor(CPF, finalidade="cadastro", declaracao=declaracao)
        corpo = json.loads(self.chamadas[0][2])
        self.assertEqual(corpo["declaracao"]["data"], "2026-12-10")
        self.assertEqual(corpo["declaracao"]["acumulado_ano"], "120000.00")
        self.assertNotIn("nome", corpo)

    def test_recusa_antes_de_enviar(self):
        with self.assertRaisesRegex(ValueError, "CPF"):
            self.api.triagem_ibs_cbs_produtor("", finalidade="cadastro")
        with self.assertRaisesRegex(ValueError, "finalidade"):
            self.api.triagem_ibs_cbs_produtor(CPF, finalidade="outra")  # type: ignore[arg-type]
        self.assertEqual(self.chamadas, [])

    def test_429_de_teto_e_simultaneas_nao_repete(self):
        for codigo in ("LIMITE_DIARIO_TRIAGEM", "TRIAGENS_SIMULTANEAS"):
            self.chamadas.clear()
            self.respostas = [erro(429, codigo), (200, {})]
            with self.assertRaises(RateLimitError):
                self.api.triagem_ibs_cbs_produtor(CPF, finalidade="cadastro")
            self.assertEqual(len(self.chamadas), 1, codigo)

    def test_429_por_minuto_repete(self):
        self.respostas = [erro(429, "RATE_LIMIT_EXCEEDED"), (200, {"nivel": 3})]
        r = self.api.triagem_ibs_cbs_produtor(CPF, finalidade="venda_de_insumo")
        self.assertEqual(r["nivel"], 3)
        self.assertEqual(len(self.chamadas), 2)

    def test_5xx_nao_repete(self):
        self.respostas = [erro(503, "TODAS_FONTES_FALHARAM"), (200, {})]
        with self.assertRaises(ServerError):
            self.api.triagem_ibs_cbs_produtor(CPF, finalidade="cadastro")
        self.assertEqual(len(self.chamadas), 1)


if __name__ == "__main__":
    unittest.main()
