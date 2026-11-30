"""CAR e ONR: montagem das requisições e regras de nova tentativa (HTTP simulado, sem rede)."""
from __future__ import annotations

import io
import json
import unittest
import urllib.error
from email.message import Message
from unittest import mock

from fiscalapi_br import FiscalAPI, RateLimitError, ServerError, __version__
from fiscalapi_br.types import CarImovelResponse  # noqa: F401  (tipos exportados)

# Valores fictícios fixos.
CAR = "SC-4200705-AB12AB12AB12AB12AB12AB12AB12AB12"
BASE = "https://api.exemplo"


class _Resposta:
    def __init__(self, corpo: bytes):
        self._corpo = corpo

    def read(self):
        return self._corpo

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def erro(status, title, **extra):
    return (status, {"detail": {"title": title, "message": "x"}}, extra)


class GeoTest(unittest.TestCase):
    def setUp(self):
        self.api = FiscalAPI("fapi_teste", base_url=BASE, max_retries=3)
        self.chamadas = []
        self.respostas = []
        self.rede_falha = False

        def urlopen(req, timeout=None):
            headers = dict(req.header_items())
            self.chamadas.append((req.get_method(), req.full_url, req.data, headers))
            if self.rede_falha:
                raise urllib.error.URLError("rede fora")
            item = self.respostas.pop(0) if self.respostas else (200, {})
            status, dados = item[0], item[1]
            extra = item[2] if len(item) > 2 else {}
            raw = json.dumps(dados).encode()
            if status >= 400:
                hdrs = Message()
                hdrs["Retry-After"] = extra.get("retry_after", "0")
                raise urllib.error.HTTPError(req.full_url, status, "erro", hdrs, io.BytesIO(raw))
            return _Resposta(raw)

        patcher = mock.patch("urllib.request.urlopen", urlopen)
        patcher.start()
        self.addCleanup(patcher.stop)

    def caminho(self, i):
        return self.chamadas[i][1].replace(BASE, "")

    def test_get_caminhos_e_parametros(self):
        self.api.consultar_car_imovel(CAR, force_fresh=True)
        self.api.consultar_car_entorno(codigo=CAR, raio_m=500, limite=200, pagina=2, geometria_saida="nenhuma")
        self.api.consultar_car_entorno(lat=-27.7116, lng=-49.3634)
        self.api.consultar_car_demonstrativo(CAR)
        self.api.consultar_car_matriculas(CAR)
        self.api.consultar_onr_imovel("cns-matricula", cns="000000", matricula="12345")
        self.api.consultar_onr_imovel("nome-imovel", "Sítio Exemplo")
        self.api.consultar_onr_entorno(bbox="-49.4,-27.8,-49.3,-27.7", camadas="registro", geometria_precisa=True)
        self.api.consultar_onr_circunscricao(-27.7116, -49.3634)
        self.assertEqual(
            [(m, self.caminho(i)) for i, (m, *_r) in enumerate(self.chamadas)],
            [
                ("GET", f"/api/consultar-car-imovel?codigo={CAR}&force_fresh=true"),
                (
                    "GET",
                    f"/api/consultar-car-entorno?codigo={CAR}&raio_m=500&limite=200&pagina=2&geometria_saida=nenhuma",
                ),
                ("GET", "/api/consultar-car-entorno?lat=-27.7116&lng=-49.3634"),
                ("GET", f"/api/consultar-car-demonstrativo?codigo={CAR}"),
                ("GET", f"/api/consultar-car-matriculas?codigo={CAR}"),
                ("GET", "/api/consultar-onr-imovel?tipo=cns-matricula&cns=000000&matricula=12345"),
                ("GET", "/api/consultar-onr-imovel?tipo=nome-imovel&valor=S%C3%ADtio+Exemplo"),
                (
                    "GET",
                    "/api/consultar-onr-entorno?bbox=-49.4%2C-27.8%2C-49.3%2C-27.7&camadas=registro&geometria_precisa=true",
                ),
                ("GET", "/api/consultar-onr-circunscricao?lat=-27.7116&lng=-49.3634"),
            ],
        )
        self.assertEqual(self.chamadas[0][3]["X-api-key"], "fapi_teste")

    def test_post_entorno_leva_geometria_no_corpo(self):
        self.respostas.append((200, {"encontrado": True, "imoveis": []}))
        anel = [[-49.36, -27.71], [-49.35, -27.71], [-49.35, -27.7], [-49.36, -27.71]]
        geometria = {"type": "Polygon", "coordinates": [anel]}
        r = self.api.consultar_car_entorno_por_geometria(geometria, buffer_m=100, limite=50, geometria_saida="nenhuma")
        self.assertTrue(r["encontrado"])
        metodo, url, corpo, headers = self.chamadas[0]
        self.assertEqual(metodo, "POST")
        self.assertEqual(url.replace(BASE, ""), "/api/consultar-car-entorno")
        self.assertEqual(headers["Content-type"], "application/json")
        self.assertEqual(
            json.loads(corpo), {"geometria": geometria, "buffer_m": 100, "limite": 50, "geometria_saida": "nenhuma"}
        )

    def test_recibo_corpo_cru_application_pdf(self):
        self.respostas.append((200, {"codigo_car": CAR}))
        pdf = b"%PDF-1.4\nconteudo ficticio"
        r = self.api.ler_recibo_car(pdf)
        self.assertEqual(r["codigo_car"], CAR)
        metodo, url, corpo, headers = self.chamadas[0]
        self.assertEqual(metodo, "POST")
        self.assertEqual(url.replace(BASE, ""), "/api/ler-recibo-car")
        self.assertEqual(headers["Content-type"], "application/pdf")
        self.assertEqual(corpo, pdf)

    def test_recibo_recusa_antes_de_enviar(self):
        with self.assertRaisesRegex(ValueError, "5 MB"):
            self.api.ler_recibo_car(b"%PDF-" + b"0" * (5 * 1024 * 1024))
        with self.assertRaisesRegex(ValueError, "não é um PDF"):
            self.api.ler_recibo_car(b"<html>")
        with self.assertRaisesRegex(ValueError, "Informe"):
            self.api.ler_recibo_car(b"")
        self.assertEqual(self.chamadas, [])
        # exatamente 5 MB com assinatura é aceito
        self.api.ler_recibo_car(b"%PDF-" + b"0" * (5 * 1024 * 1024 - 5))
        self.assertEqual(len(self.chamadas), 1)

    def test_validacao_local(self):
        with self.assertRaisesRegex(ValueError, "código do CAR"):
            self.api.consultar_car_imovel(" ")
        with self.assertRaisesRegex(ValueError, "Informe codigo"):
            self.api.consultar_car_entorno()
        with self.assertRaisesRegex(ValueError, "um modo de busca só"):
            self.api.consultar_car_entorno(codigo=CAR, bbox="1,2,3,4")
        with self.assertRaisesRegex(ValueError, "lat e lng"):
            self.api.consultar_car_entorno(lat=-27.7)
        with self.assertRaisesRegex(ValueError, "cns e matricula"):
            self.api.consultar_onr_imovel("cns-matricula", cns="000000")
        with self.assertRaisesRegex(ValueError, "valor"):
            self.api.consultar_onr_imovel("ccir")
        self.assertEqual(self.chamadas, [])

    def test_demonstrativo_nao_repete_5xx(self):
        for status in (500, 502, 503, 504):
            self.chamadas.clear()
            self.respostas[:] = [erro(status, "FONTE_OCUPADA"), (200, {})]
            with self.assertRaises(ServerError):
                self.api.consultar_car_demonstrativo(CAR)
            self.assertEqual(len(self.chamadas), 1, status)

    def test_outras_rotas_repetem_uma_vez_em_503(self):
        self.respostas[:] = [erro(503, "FONTE_OCUPADA", retry_after="0"), (200, {"encontrado": True})]
        with mock.patch("time.sleep") as dorme:
            r = self.api.consultar_car_imovel(CAR)
        self.assertTrue(r["encontrado"])
        self.assertEqual(len(self.chamadas), 2)
        dorme.assert_called_once_with(0.0)  # honra o Retry-After

        self.chamadas.clear()
        self.respostas[:] = [erro(503, "FONTE_OCUPADA"), erro(503, "FONTE_OCUPADA"), (200, {})]
        with mock.patch("time.sleep"), self.assertRaises(ServerError):
            self.api.consultar_onr_entorno(lat=-27.7, lng=-49.3)
        self.assertEqual(len(self.chamadas), 2)

        # os POSTs seguem a mesma regra
        self.chamadas.clear()
        self.respostas[:] = [erro(503, "RECIBO_OCUPADO"), erro(503, "RECIBO_OCUPADO")]
        with mock.patch("time.sleep"), self.assertRaises(ServerError):
            self.api.ler_recibo_car(b"%PDF-1.4")
        self.assertEqual(len(self.chamadas), 2)

    def test_outras_rotas_nao_repetem_500_502_504(self):
        for status in (500, 502, 504):
            self.chamadas.clear()
            self.respostas[:] = [erro(status, "ERRO"), (200, {})]
            with self.assertRaises(ServerError):
                self.api.consultar_car_matriculas(CAR)
            self.assertEqual(len(self.chamadas), 1, status)

    def test_falha_de_rede_nao_repete_em_geo(self):
        self.rede_falha = True
        with self.assertRaisesRegex(Exception, "Falha ao conectar"):
            self.api.consultar_car_imovel(CAR)
        self.assertEqual(len(self.chamadas), 1)

    def test_429_de_teto_e_simultaneas_nunca_repete(self):
        casos = [
            ("demonstrativo", "LIMITE_DIARIO_DEMONSTRATIVO"),
            ("imovel", "LIMITE_DIARIO_QUALQUER"),
            ("imovel", "CONSULTAS_SIMULTANEAS"),
        ]
        for rota, codigo in casos:
            self.chamadas.clear()
            self.respostas[:] = [erro(429, codigo), (200, {})]
            chamar = self.api.consultar_car_demonstrativo if rota == "demonstrativo" else self.api.consultar_car_imovel
            with mock.patch("time.sleep"), self.assertRaises(RateLimitError) as ctx:
                chamar(CAR)
            self.assertEqual(ctx.exception.code, codigo)
            self.assertEqual(len(self.chamadas), 1, codigo)

    def test_429_rate_limit_continua_repetindo(self):
        for chamar in (self.api.consultar_car_imovel, self.api.consultar_car_demonstrativo):
            self.chamadas.clear()
            self.respostas[:] = [(429, {"error": "RATE_LIMIT_EXCEEDED"}), (200, {"encontrado": True})]
            with mock.patch("time.sleep"):
                chamar(CAR)
            self.assertEqual(len(self.chamadas), 2)

    def test_metodos_fora_de_geo_seguem_como_antes(self):
        self.respostas[:] = [(503, {}), (502, {}), (200, {})]
        with mock.patch("time.sleep"):
            self.api.consultar_cnpj(cnpj="11222333000181")
        self.assertEqual(len(self.chamadas), 3)
        self.chamadas.clear()
        self.respostas[:] = [(429, {"error": "RATE_LIMIT_EXCEEDED"}), (200, {})]
        with mock.patch("time.sleep"):
            self.api.consultar_cnpj(cnpj="11222333000181")
        self.assertEqual(len(self.chamadas), 2)
        sem = FiscalAPI("fapi_teste", base_url=BASE, max_retries=0)
        self.chamadas.clear()
        self.respostas[:] = [(503, {})]
        with self.assertRaises(ServerError):
            sem.consultar_cnpj(cnpj="11222333000181")
        self.assertEqual(len(self.chamadas), 1)

    def test_erro_expoe_codigo_de_detail_title(self):
        self.respostas[:] = [erro(402, "SALDO_INSUFICIENTE")]
        from fiscalapi_br import InsufficientBalanceError

        with self.assertRaises(InsufficientBalanceError) as ctx:
            self.api.consultar_car_imovel(CAR)
        self.assertEqual(ctx.exception.code, "SALDO_INSUFICIENTE")

    def test_mensagem_do_erro_vem_de_detail_message(self):
        from fiscalapi_br import BadRequestError, InsufficientBalanceError

        self.respostas[:] = [(402, {"detail": {"title": "SALDO_INSUFICIENTE", "message": "Saldo insuficiente."}})]
        with self.assertRaises(InsufficientBalanceError) as ctx:
            self.api.consultar_car_imovel(CAR)
        self.assertEqual(str(ctx.exception), "Saldo insuficiente.")
        # detail em texto continua como antes
        self.respostas[:] = [(400, {"detail": "Parâmetro inválido"})]
        with self.assertRaises(BadRequestError) as ctx:
            self.api.consultar_car_imovel(CAR)
        self.assertEqual(str(ctx.exception), "Parâmetro inválido")

    def test_503_com_retry_after_2_espera_2_segundos(self):
        self.respostas[:] = [erro(503, "FONTE_OCUPADA", retry_after="2"), (200, {})]
        with mock.patch("time.sleep") as dorme:
            self.api.consultar_car_imovel(CAR)
        self.assertEqual(len(self.chamadas), 2)
        dorme.assert_called_once_with(2.0)

    def test_versao(self):
        self.assertEqual(__version__, "0.8.0")


if __name__ == "__main__":
    unittest.main()
