# FiscalAPI SDK Python

SDK oficial em Python da [FiscalAPI](https://fiscalapi.com.br) para consultar inscrição estadual (SINTEGRA) nos 27 estados, CNPJ na Receita Federal, Simples Nacional, certidões (CND estadual, CND Federal, CNDT, CRF/FGTS), XML de NF-e e de CT-e pela chave e imóvel rural no CNIR/CAFIR e no SIGEF. O Monitor de NF-e acompanha a nota pela chave, sem certificado, e avisa no seu webhook quando ela é cancelada.

Cobre também NFS-e por chave, DIFAL de saída por UF, emissão de NFS-e Nacional, perfil do produtor rural e triagem IBS/CBS do produtor rural. Pacote `fiscalapi-br` no PyPI. Documentação: [docs.fiscalapi.com.br](https://docs.fiscalapi.com.br) e [guia Python](https://docs.fiscalapi.com.br/docs/guias/python-lote).

- Zero dependências (só a biblioteca padrão).
- Python 3.9 ou superior.
- Novas tentativas automáticas em `429` e em falhas temporárias.
- Erros tipados para chave inválida, falta de saldo e limite de requisições.

## Instalação

```bash
pip install fiscalapi-br
```

## Antes de começar

1. Crie sua conta em [app.fiscalapi.com.br](https://app.fiscalapi.com.br) e copie a chave de API no painel.
2. **Plano ou recarga:** pela API, toda consulta pede plano ou saldo, a partir de R$ 50 por mês. As 10 consultas grátis do mês são só no painel: teste lá antes de assinar. Sem plano nem saldo, a API responde `402` (`InsufficientBalanceError`). Sem chave, `403` (`AuthenticationError`).
3. Planos e consumo de créditos: [docs.fiscalapi.com.br](https://docs.fiscalapi.com.br/docs/referencia/plans-and-limits).

## Uso rápido

```python
from fiscalapi_br import FiscalAPI

api = FiscalAPI("sua-chave")          # ou defina FISCALAPI_API_KEY

# CNPJ na Receita Federal
empresa = api.consultar_cnpj("68178106000113")
print(empresa["result"]["razao_social"], empresa["result"]["situacao_cadastral"])

# Inscrição estadual de um produtor rural pelo CPF, em MT (CPF fictício)
resp = api.consultar_ie(uf="MT", cpf="52998224725")
for ie in resp["results"]:
    print(ie["inscricao_estadual"], ie["situacao_ie"], ie["municipio"])
```

## Métodos

| Método | Endpoint | O que retorna |
|---|---|---|
| `consultar_ie(uf, cpf=/cnpj=/ie=, secundarias=False)` | [`GET /api/consultar`](https://docs.fiscalapi.com.br/docs/consulta-ie/consultar-ie) | [Inscrições estaduais](https://fiscalapi.com.br/consulta-inscricao-estadual/) em uma UF |
| `consultar_ie_todos(cpf=/cnpj=/ie=, secundarias=False)` | [`GET /api/consultar-ie-todos`](https://docs.fiscalapi.com.br/docs/consulta-ie/consultar-ie-todos) | Inscrições em todos os estados |
| `consultar_cnpj(cnpj, force_fresh=False)` | [`GET /api/consultar-cnpj`](https://docs.fiscalapi.com.br/docs/enriquecimento/consultar-cnpj) | [Dados cadastrais do CNPJ](https://fiscalapi.com.br/consulta-cnpj/) na Receita Federal, com o [regime tributário](https://fiscalapi.com.br/consulta-regime-tributario-cnpj/) |
| `consultar_cnd(uf, cpf=/cnpj=)` | [`GET /api/consultar-cnd`](https://docs.fiscalapi.com.br/docs/cnd/consultar-cnd) | [CND estadual](https://fiscalapi.com.br/cnd-estadual/) (ICMS) com PDF |
| `consultar_cnd_todos(cpf=/cnpj=)` | [`GET /api/consultar-cnd-todos`](https://docs.fiscalapi.com.br/docs/cnd/consultar-cnd-todos) | CND estadual em todos os estados disponíveis |
| `consultar_cnd_federal(cnpj= \| cpf= + data_nascimento=, emitir_nova=False)` | [`GET /api/consultar-cnd-federal`](https://docs.fiscalapi.com.br/docs/certidoes-federais/consultar-cnd-federal) | [CND Federal](https://fiscalapi.com.br/cnd-federal/) (Receita Federal + PGFN) |
| `consultar_cndt(cpf=/cnpj=)` | [`GET /api/consultar-cndt`](https://docs.fiscalapi.com.br/docs/certidoes-federais/consultar-cndt) | [CNDT](https://fiscalapi.com.br/cndt/), certidão de débitos trabalhistas |
| `consultar_crf_fgts(cpf=/cnpj=)` | [`GET /api/consultar-crf-fgts`](https://docs.fiscalapi.com.br/docs/certidoes-federais/consultar-crf-fgts) | [CRF/FGTS](https://fiscalapi.com.br/crf-fgts/), regularidade do FGTS |
| `consultar_certidoes_todas(cpf=/cnpj=, skip_estaduais=False)` | [`GET /api/certidoes-todas`](https://docs.fiscalapi.com.br/docs/certidoes-federais/certidoes-todas) | [Todas as certidões](https://fiscalapi.com.br/certidoes/) em uma chamada |
| `consultar_simples_nacional(cnpj)` | [`GET /api/consultar-simples-nacional`](https://docs.fiscalapi.com.br/docs/enriquecimento/consultar-simples-nacional) | Situação no [Simples Nacional](https://fiscalapi.com.br/consulta-simples-nacional/) e SIMEI |
| `consultar_nfse(chave, danfse=False)` | [`GET /api/consultar-nfse`](https://docs.fiscalapi.com.br/docs/nfse/consultar-nfse) | [NFS-e por chave](https://fiscalapi.com.br/consulta-nfse/) (padrão nacional), sem certificado |
| `consultar_nfe_xml(chave, certificado=, senha=, manifestar=True)` | [`POST /api/consultar-nfe-xml`](https://docs.fiscalapi.com.br/docs/nfe/consultar-nfe-chave) | [XML completo da NF-e](https://fiscalapi.com.br/nfe-por-chave/), com certificado A1 |
| `consultar_cte_xml(chave, certificado=, senha=)` | [`POST /api/consultar-cte-xml`](https://docs.fiscalapi.com.br/docs/cte/consultar-cte-xml) | [XML completo do CT-e](https://fiscalapi.com.br/cte-por-chave/), com certificado A1 |
| `cadastrar_chaves_monitor_nfe(chaves, prazo_dias=)` | [`POST /api/monitor-nfe/chaves`](https://docs.fiscalapi.com.br/docs/monitor-nfe/cadastrar-chaves) | Coloca até 1.000 chaves no [Monitor de NF-e](https://fiscalapi.com.br/monitor-nfe/) |
| `remover_chaves_monitor_nfe(chaves)` / `remover_chave_monitor_nfe(chave)` | [`POST /api/monitor-nfe/chaves/remover`](https://docs.fiscalapi.com.br/docs/monitor-nfe/remover-chaves) / `DELETE /api/monitor-nfe/chaves/{chave}` | Para de monitorar |
| `listar_chaves_monitor_nfe(status=, ativo=, alterado_desde=, cursor=, limite=)` / `iterar_chaves_monitor_nfe(...)` | [`GET /api/monitor-nfe/chaves`](https://docs.fiscalapi.com.br/docs/monitor-nfe/consultar-chaves) | Chaves monitoradas (uma página / todas) |
| `consultar_chave_monitor_nfe(chave)` | [`GET /api/monitor-nfe/chaves/{chave}`](https://docs.fiscalapi.com.br/docs/monitor-nfe/consultar-chaves) | Situação, eventos e entregas que falharam |
| `cadastrar_webhook_monitor_nfe(url)`, `consultar_webhook_monitor_nfe()`, `remover_webhook_monitor_nfe()`, `rotacionar_segredo_webhook_monitor_nfe()`, `testar_webhook_monitor_nfe()` | [`/api/monitor-nfe/webhook`](https://docs.fiscalapi.com.br/docs/monitor-nfe/webhook) | Webhook dos avisos |
| `consultar_car_imovel(codigo, force_fresh=)` | [`GET /api/consultar-car-imovel`](https://docs.fiscalapi.com.br/docs/car/imovel) | [Imóvel no CAR](https://fiscalapi.com.br/consulta-car/) (Cadastro Ambiental Rural) com o polígono |
| `consultar_car_entorno(codigo= \| lat=, lng= \| bbox=, raio_m=, limite=, pagina=, geometria_saida=)` | [`GET /api/consultar-car-entorno`](https://docs.fiscalapi.com.br/docs/car/entorno) | Imóveis do CAR numa área |
| `consultar_car_entorno_por_geometria(geometria, buffer_m=, limite=, pagina=, geometria_saida=)` | [`POST /api/consultar-car-entorno`](https://docs.fiscalapi.com.br/docs/car/entorno) | Imóveis do CAR que cruzam um polígono GeoJSON |
| `consultar_car_demonstrativo(codigo, force_fresh=)` | [`GET /api/consultar-car-demonstrativo`](https://docs.fiscalapi.com.br/docs/car/demonstrativo) | Demonstrativo do CAR (áreas, situação, restrições) |
| `consultar_car_matriculas(codigo, force_fresh=)` | [`GET /api/consultar-car-matriculas`](https://docs.fiscalapi.com.br/docs/car/matriculas) | Matrículas vinculadas e de sobreposição de um CAR |
| `ler_recibo_car(pdf)` | [`POST /api/ler-recibo-car`](https://docs.fiscalapi.com.br/docs/car/recibo) | Dados do recibo de inscrição do CAR (PDF até 5 MB) |
| `consultar_onr_imovel(tipo, valor \| cns=, matricula=)` | [`GET /api/consultar-onr-imovel`](https://docs.fiscalapi.com.br/docs/onr/imovel) | [Imóvel no ONR](https://fiscalapi.com.br/consulta-onr/) (Registro de Imóveis) por identificador |
| `consultar_onr_entorno(lat=, lng= \| bbox=, raio_m=, camadas=, geometria_precisa=)` | [`GET /api/consultar-onr-entorno`](https://docs.fiscalapi.com.br/docs/onr/entorno) | Imóveis do ONR numa área |
| `consultar_onr_circunscricao(lat, lng)` | [`GET /api/consultar-onr-circunscricao`](https://docs.fiscalapi.com.br/docs/onr/circunscricao) | Cartório responsável por um ponto |
| `criar_empresa_nfse(empresa)`, `listar_empresas_nfse()`, `obter_empresa_nfse(empresa_id)`, `atualizar_empresa_nfse(empresa_id, mudancas)` | [`/api/nfse/empresas`](https://docs.fiscalapi.com.br/docs/emissao-nfse/empresas) | Empresas emissoras de NFS-e |
| `enviar_certificado_nfse(certificado, senha=)` / `excluir_certificado_nfse(raiz)` | [`PUT /api/nfse/certificados`](https://docs.fiscalapi.com.br/docs/emissao-nfse/certificados) / `DELETE /api/nfse/certificados/{raiz}` | Certificado A1 da empresa (multipart) |
| `emitir_nfse(nota, idempotency_key=)` | [`POST /api/nfse/notas`](https://docs.fiscalapi.com.br/docs/emissao-nfse/emitir-nota) | [Emite NFS-e](https://fiscalapi.com.br/emissao-nfse/) (assíncrono, `202`) |
| `obter_nfse(nota_id)`, `listar_nfse(status=, ambiente=, referencia=, atualizada_desde=, cursor=, limite=)` / `iterar_nfse(...)` | [`GET /api/nfse/notas`](https://docs.fiscalapi.com.br/docs/emissao-nfse/consultar-notas) | NFS-e emitidas (uma / uma página / todas) |
| `cancelar_nfse(nota_id, motivo=, justificativa=)`, `substituir_nfse(nota_id, substituicao)` | [`POST /api/nfse/notas/{id}/cancelamento`](https://docs.fiscalapi.com.br/docs/emissao-nfse/cancelar-substituir) e `/substituicao` | Cancela ou substitui |
| `baixar_xml_nfse(nota_id)` / `baixar_pdf_nfse(nota_id)` | [`GET /api/nfse/notas/{id}/xml`](https://docs.fiscalapi.com.br/docs/emissao-nfse/consultar-notas) e `/pdf` | XML autorizado (`str`) e DANFSe (`bytes`) |
| `configurar_webhook_nfse(url)`, `obter_webhook_nfse()`, `remover_webhook_nfse()`, `reenviar_webhook_nfse(nota_id)` | [`/api/nfse/webhook`](https://docs.fiscalapi.com.br/docs/emissao-nfse/webhook) | Webhook da emissão |
| `consultar_difal_saida(competencia, certificado=, senha=, ufs=)` | [`POST /api/consultar-difal-saida`](https://docs.fiscalapi.com.br/docs/difal/consultar-difal-saida) | [DIFAL de saída](https://fiscalapi.com.br/consulta-difal/) por UF de destino (Beta) |
| `consultar_sigef(cpf=/cnpj=)` | [`GET /api/consultar-sigef`](https://docs.fiscalapi.com.br/docs/sigef/parcelas) | Parcelas certificadas no SIGEF/INCRA |
| `consultar_sigef_parcela(uuid, force_fresh=False)` | [`GET /api/consultar-sigef-parcela`](https://docs.fiscalapi.com.br/docs/sigef/parcela-por-uuid) | Uma parcela com polígono, vértices e confrontantes |
| `consultar_cnir(cpf=/cnpj=)` | [`GET /api/consultar-cnir`](https://docs.fiscalapi.com.br/docs/cnir/imoveis-rurais) | [Imóveis rurais no CNIR/CAFIR](https://fiscalapi.com.br/cnir-cafir/) |
| `perfil_produtor(cpf=/cnpj=)` | `GET /api/perfil-produtor` | Perfil consolidado do produtor |
| `triagem_ibs_cbs_produtor(cpf, finalidade=, nome=, declaracao=)` | [`POST /api/triagem-ibs-cbs-produtor`](https://docs.fiscalapi.com.br/docs/triagem-ibs-cbs/produtor-rural) | [Triagem IBS/CBS do produtor rural](https://fiscalapi.com.br/triagem-ibs-cbs-produtor-rural/): nível de indício de 1 a 4 |

Ainda sem método neste SDK, só pela API REST: [NFC-e por chave](https://fiscalapi.com.br/consulta-nfce/) ([como chamar](#nfc-e-por-chave-rota-rest)) e [XML de NF-e sem certificado](https://fiscalapi.com.br/xml-nfe-sem-certificado/) ([documentação](https://docs.fiscalapi.com.br/docs/nfe/consultar-nfe-xml-sem-certificado)).

Informe **um** documento por chamada (`cpf`, `cnpj` ou, onde couber, `ie`). Pontuação é aceita. Todas as respostas são `dict` com o JSON da API; os tipos em `fiscalapi_br.types` ajudam no autocompletar.

## Exemplos

### Inscrição Estadual em todos os estados

```python
resp = api.consultar_ie_todos(cnpj="12.345.678/0001-95")
if not resp.get("complete", True):
    print("Algum estado não respondeu; tente de novo antes de concluir que não há IE.")
for uf in resp["results"]:
    for ie in uf["results"]:
        print(uf["uf"], ie["inscricao_estadual"], ie["situacao_ie"])
```

### CNPJ

```python
empresa = api.consultar_cnpj("12345678000195")
print(empresa["result"]["razao_social"], empresa["result"]["situacao_cadastral"])

# Regime tributário: "SIMPLES NACIONAL", "MEI", "LUCRO PRESUMIDO", "LUCRO REAL"...
regime = empresa["result"].get("enquadramento_tributario") or {}
print(regime.get("irpj"), regime.get("ano_calendario"), regime.get("fonte"))

# Dado atual, sem cache (consome mais créditos):
api.consultar_cnpj("12345678000195", force_fresh=True)
```

### Simples Nacional

```python
r = api.consultar_simples_nacional("11222333000181")
print(r["optante_simples"], r["situacao_simei"], r["regime_regular_ibs"])
```

### NFS-e por chave

```python
nfse = api.consultar_nfse(
    "35503082211222333000181000000000012326100000045676",
    danfse=True,  # opcional: PDF do DANFSe em base64
)
print(nfse["emitente"]["razao_social"], nfse["tributacao_municipal"]["valor_servico"])
```

Uma consulta nova leva de 30 a 60 segundos. Só a NFS-e entregue é cobrada.

### Certidões com PDF

```python
import base64

cnd = api.consultar_cnd("MT", cpf="12345678909")
resultado = cnd["result"]
print(resultado["status"], resultado["validade_iso"])
if resultado.get("pdf_base64"):
    with open("cnd-mt.pdf", "wb") as f:
        f.write(base64.b64decode(resultado["pdf_base64"]))

federal = api.consultar_cnd_federal(cnpj="12345678000195")
# CPF: a Receita exige a data de nascimento (DD/MM/AAAA ou AAAA-MM-DD)
federal_pf = api.consultar_cnd_federal(cpf="12345678909", data_nascimento="12/04/1985")
trabalhista = api.consultar_cndt(cnpj="12345678000195")
fgts = api.consultar_crf_fgts(cnpj="12345678000195")
```

O campo `status` vem como `negativa`, `positiva`, `positiva_com_efeitos_de_negativa`, `nao_contribuinte`, `sem_certidao` ou `erro`.

### XML de NF-e por chave

```python
resp = api.consultar_nfe_xml(
    "35260112345678000195550010000012341000012345",
    certificado="certificado.pfx",   # caminho, bytes do arquivo ou base64
    senha="senha-do-certificado",
)
nota = resp["resultados"][0]
if nota["status"] == "ok":
    with open(f"{nota['chave']}.xml", "w", encoding="utf-8") as f:
        f.write(nota["xml"])
else:
    print(nota["status"], nota["mensagem"])
```

O certificado A1 precisa ser de um participante da nota (emitente, destinatário, transportador ou autorizado) e **não é armazenado** pela API. Só há cobrança quando o XML é devolvido.

### XML de CT-e por chave

```python
cte = api.consultar_cte_xml(
    "51261011222333000181570010000001231123456784",
    certificado="certificado.pfx",   # caminho, bytes do arquivo ou base64
    senha="senha-do-certificado",
)
if cte["status"] == "ok":
    with open(f"{cte['chave']}.xml", "w", encoding="utf-8") as f:
        f.write(cte.get("xml") or "")
else:
    print(cte["status"], cte["mensagem"])
```

Aceita CT-e (modelo 57), CT-e OS (67) e GTV-e (64). O certificado A1 precisa ser de um participante do documento (emitente, tomador, remetente, destinatário, expedidor ou recebedor) e **não é armazenado** pela API. Só há cobrança quando o XML é devolvido.

### NFC-e por chave (rota REST)

Para consultar um cupom fiscal eletrônico (NFC-e, modelo 65) só com a chave de acesso, sem certificado, chame a rota direto, com a mesma chave de API do SDK:

```bash
curl --max-time 100 -X POST "https://api.fiscalapi.com.br/api/consultar-nfce" \
  -H "X-API-Key: $FISCALAPI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"chave":"35261199999999000191650010000000011000000017"}'
```

A chave de acesso do exemplo é fictícia: com a [chave de homologação](https://docs.fiscalapi.com.br/docs/getting-started/homologacao) (`fapi_test_`), ela devolve um cupom de teste, sem custo. Trate a resposta pelo campo `status`: em `ok`, `situacao.codigo` vem `autorizada` ou `cancelada` (ou `desconhecida`, se não deu para conferir na hora) e `nota` traz `emitente`, `itens`, `valor_total` e `pagamentos`. Os outros valores são `nao_encontrado`, `erro` e `uf_indisponivel`.

| Rota | O que volta | Estados | Starter | Pro | Enterprise |
|---|---|---|---|---|---|
| [`POST /api/consultar-nfce`](https://docs.fiscalapi.com.br/docs/nfce/consultar-nfce) | Nota completa: emitente, itens, totais, pagamentos e situação | 24 (em AC, ES e RR, só a situação) | R$ 0,20 | R$ 0,13 | R$ 0,07 |
| [`POST /api/consultar-nfce-situacao`](https://docs.fiscalapi.com.br/docs/nfce/consultar-nfce-situacao) | Se o cupom existe, está autorizado ou foi cancelado | 27 | R$ 0,04 | R$ 0,025 | R$ 0,01 |

Preço por nota encontrada, com os créditos do plano. Nota não encontrada e falha não são cobradas. As duas rotas cobrem, em geral, notas dos últimos 6 meses; em SC e na PB, a nota completa vai até 5 anos. Limite por conta: 30 consultas por minuto e 6 ao mesmo tempo, somando as duas rotas.

### CAR e ONR

```python
car = api.consultar_car_imovel("SC-4200705-AB12AB12AB12AB12AB12AB12AB12AB12")
if car["source_status"]["status"] == "error":
    pass  # fonte fora: encontrado vem None e a consulta não é cobrada
elif car["encontrado"]:
    print(car["imovel"]["area_ha"], car["imovel"]["municipio"])

# Entorno de um ponto, sem os polígonos
entorno = api.consultar_car_entorno(lat=-27.7116, lng=-49.3634, raio_m=1000, geometria_saida="nenhuma")

# ONR por cartório e matrícula
onr = api.consultar_onr_imovel("cns-matricula", cns="000000", matricula="12345")

# Recibo de inscrição (PDF cru, até 5 MB): bytes ou caminho do arquivo
recibo = api.ler_recibo_car("recibo.pdf")
```

`encontrado` é `None` quando a fonte está fora: confira `source_status` antes de tratar como "não encontrado". Cada chamada respondida cobra 1 consulta. No entorno por código, o CAR de referência abre a página 1 (que pode ter limite + 1 itens) e não se repete nas páginas seguintes. Nas rotas de CAR e ONR o SDK repete no máximo uma vez, só em `503` (respeitando `Retry-After`); o demonstrativo não repete em erro `5xx`, e o `429` de teto diário (`LIMITE_DIARIO_*`) ou de consultas simultâneas (`CONSULTAS_SIMULTANEAS`) nunca é repetido. O recibo que passa de 5 MB ou não começa com `%PDF-` é recusado antes do envio (`ValueError`).

### Monitor de NF-e por chave

Cadastre as chaves e a FiscalAPI acompanha cada nota na SEFAZ por até 180 dias. Quando a nota é cancelada, denegada ou recebe um evento (carta de correção, por exemplo), chega um aviso no seu webhook. Sem certificado.

```python
# 1. Webhook (uma vez). Guarde o segredo: ele só volta aqui.
segredo = api.cadastrar_webhook_monitor_nfe("https://seu-sistema.com/fiscalapi/avisos")["segredo"]

# 2. Chaves: até 1.000 por chamada
r = api.cadastrar_chaves_monitor_nfe(
    ["35261111222333000181550010000001231123456787"],
    prazo_dias=180,  # opcional, de 1 a 180
)
print(r["aceitas"], r["valor_cobrado"])
for item in r["resultados"]:
    if item["situacao"] == "invalida":
        print(item["chave"], item["motivo"])

# 3. Consultar e listar
nota = api.consultar_chave_monitor_nfe("35261111222333000181550010000001231123456787")
for item in api.iterar_chaves_monitor_nfe(alterado_desde="2026-11-21T00:00:00-03:00"):
    print(item["chave"], item["status"], item["entregas_falhas"])
```

Cobra uma vez por chave aceita. Chave já monitorada não é cobrada de novo; chave inválida volta com `motivo` e não é cobrada. Sem saldo para todas, `InsufficientBalanceError` e nenhuma entra.

**Receber o aviso.** Confira a assinatura com o corpo **bruto** (antes de interpretar o JSON):

```python
import os
from flask import Flask, request
from fiscalapi_br import verificar_assinatura

app = Flask(__name__)

@app.post("/fiscalapi/avisos")
def avisos():
    if not verificar_assinatura(
        request.get_data(),
        request.headers.get("X-FiscalAPI-Assinatura"),
        request.headers.get("X-FiscalAPI-Timestamp"),
        os.environ["FISCALAPI_WEBHOOK_SEGREDO"],
        tolerancia=300,  # padrão, em segundos
    ):
        return "", 401
    aviso = request.get_json()
    # deduplique por aviso["id"]: a entrega é "pelo menos uma vez"
    return "", 200  # responda 2xx em até 10 s
```

A assinatura é `v1=` + HMAC-SHA256 do segredo inteiro (`whsec_...`) sobre `"{timestamp}." + corpo`. Depois de `rotacionar_segredo_webhook_monitor_nfe()`, o cabeçalho traz `v1=nova,v1=anterior` por 24 h: o helper aceita qualquer uma. Tipos de aviso: `nfe.status_alterado`, `nfe.evento_registrado`, `nfe.monitoramento_encerrado` e `teste`. Detalhes: [documentação do monitor](https://docs.fiscalapi.com.br/docs/monitor-nfe/visao-geral).

### Emissão de NFS-e Nacional

Emita a NFS-e do padrão nacional pela sua empresa, assinada com o certificado A1 dela. A nota é processada em segundos e o resultado chega por webhook. Homologação é grátis (1.000 notas por mês); em produção, só a nota autorizada é cobrada.

**Primeira nota (homologação):**

```python
import os
from pathlib import Path

from fiscalapi_br import FiscalAPI

api = FiscalAPI(os.environ["FISCALAPI_API_KEY"])

# 1. Certificado A1 (e-CNPJ ICP-Brasil) da empresa, uma vez
api.enviar_certificado_nfse("empresa.pfx", senha=os.environ["SENHA_CERTIFICADO"])

# 2. Empresa emissora (fictícia: troque pelos dados da sua)
empresa = api.criar_empresa_nfse({
    "cnpj": "11.222.333/0001-81",
    "razao_social": "Exemplo Servicos de Tecnologia Ltda",
    "im": "123456",
    "cod_mun_ibge": "4106902",  # Curitiba
    "regime": {"op_simp_nac": 3, "reg_ap_trib_sn": 1},  # ME/EPP do Simples
    "serie": "00001",
})

# 3. Webhook (opcional). O segredo só volta no primeiro cadastro: guarde-o.
segredo = api.configurar_webhook_nfse("https://seu-sistema.com.br/webhooks/nfse")["segredo"]

# 4. Emita
nota = api.emitir_nfse({
    "empresa_id": empresa["id"],
    "ambiente": "homologacao",
    "referencia": "teste-0001",  # o seu id do pedido; obrigatório em produção
    "preset": "simples_servico",
    "competencia": "2026-11-22",
    "tomador": {"tipo": "cnpj", "documento": "12.345.678/0001-95", "nome": "Cliente Exemplo Comercio Ltda"},
    "servico": {
        "codigo_tributacao_nacional": "01.07.01",
        "descricao": "Suporte técnico em informática, novembro de 2026",
    },
    "valores": {"valor_servico": "1500.00", "percentual_tributos_aproximado": "6.00"},
})
print(nota["id"], nota["status"])  # "pendente"; avisos em nota["avisos"]

# 5. Sem webhook, consulte
atual = api.obter_nfse(nota["id"])
if atual["status"] == "autorizada":
    Path("danfse.pdf").write_bytes(api.baixar_pdf_nfse(nota["id"]))
    Path("nfse.xml").write_text(api.baixar_xml_nfse(nota["id"]), encoding="utf-8")
elif atual["status"] == "rejeitada":
    print(atual["erros"])  # [{"codigo": ..., "descricao": ...}]
```

Para produção, troque `ambiente` para `"producao"` e mande sempre a `referencia` (ou `idempotency_key=`): repetir o mesmo pedido devolve a nota que já existe, sem emitir outra. Com ela, o SDK também repete a chamada em falha de rede e `5xx`. Sem nenhuma das duas, `emitir_nfse` em produção levanta `ValueError` antes de chamar a API. Valores podem ir como `str` ou `Decimal`.

**Cancelar, substituir e sincronizar:**

```python
api.cancelar_nfse(nota_id, motivo=1, justificativa="Valor do serviço informado errado na nota.")

nova = api.substituir_nfse(nota_id, {
    "referencia": "pedido-1001-v2",
    "motivo": "99",
    "justificativa": "Descrição corrigida a pedido do cliente.",
    "competencia": "2026-11-20",
    "tomador": tomador,
    "servico": servico,
    "valores": {**valores, "iss": {"tributacao": 1}},
})

for n in api.iterar_nfse(ambiente="producao", atualizada_desde=ultimo_updated_at):
    ...  # trate repetidos pelo id
```

**Receber o aviso.** O webhook da emissão usa o mesmo esquema de assinatura do Monitor de NF-e, e o mesmo helper serve:

```python
from fiscalapi_br import verificar_assinatura

@app.post("/webhooks/nfse")
def aviso_nfse():
    ok = verificar_assinatura(
        request.get_data(),  # corpo bruto, antes do JSON
        request.headers.get("X-FiscalAPI-Assinatura"),
        request.headers.get("X-FiscalAPI-Timestamp"),
        os.environ["FISCALAPI_NFSE_WEBHOOK_SEGREDO"],
    )
    if not ok:
        return "", 401
    aviso = request.get_json()
    # aviso["evento"]: autorizada, rejeitada, cancelada, substituida ou cancelamento_recusado
    # deduplique por X-FiscalAPI-Entrega + aviso["updated_at"]; filtre por aviso["ambiente"]
    return "", 204  # responda 2xx em até 10 s
```

Erros da API chegam com o código em `e.code` (ex.: `NFSE_DADOS_INVALIDOS`, com a lista em `e.body["erros"]`; `NFSE_REFERENCIA_EM_USO`; `NFSE_TERMOS_PENDENTES`). Campos, presets, IBS/CBS e a tabela de erros: [documentação da emissão](https://docs.fiscalapi.com.br/docs/emissao-nfse/visao-geral).

### DIFAL de saída por UF de destino (Beta)

```python
difal = api.consultar_difal_saida(
    "2026-10",
    certificado="certificado-do-emitente.pfx",   # caminho, bytes do arquivo ou base64
    senha="senha-do-certificado",
    ufs=["RS", "SC"],   # omita para as 10 UFs
)
for uf in difal["ufs"]:
    print(uf["uf"], uf["status"], uf["valor_em_aberto"])
    for nota in uf["notas"]:
        if nota["em_aberto"]:
            print("  ", nota["serie"], nota["numero"], nota["situacao_guia_difal"], nota["valor_em_aberto"])
if not difal["completo"]:
    print("Alguma UF não veio completa: os totais podem estar incompletos.")
```

Lista as NF-e do mês com DIFAL e FCP destacados, a situação da guia de cada nota e o valor em aberto, nas UFs de destino AC, AP, DF, GO, MS, MT, RR, RS, SC e SE. O certificado A1 é o do **emitente** das notas e **não é armazenado** pela API. Só `paga` quita: `sem_guia_no_portal`, `pendente_pagamento` e `geracao_rejeitada` somam em `valor_em_aberto`, menos em DF, GO e MT, onde a guia é emitida no sistema da SEFAZ e a nota `sem_guia_no_portal` soma em `valor_a_conferir`. Cobra 1 consulta por UF com `status` `ok`. Guia emitida fora do portal (ERP, Portal GNRE) não aparece. Detalhes: [documentação](https://docs.fiscalapi.com.br/docs/difal/consultar-difal-saida).

### Imóvel rural

```python
sigef = api.consultar_sigef(cpf="12345678909")
for parcela in (sigef["result"] or {}).get("parcelas", []):
    print(parcela["denominacao"], parcela["area_ha"], parcela["municipio"], parcela["uf"])

parcela = api.consultar_sigef_parcela("0f1e2d3c-4b5a-6978-8a9b-0c1d2e3f4a5b")
print(parcela["result"]["geometria_wkt"])

cnir = api.consultar_cnir(cpf="12345678909")
print(cnir["total_imoveis"], "imóveis")
```

### Perfil do produtor

```python
perfil = api.perfil_produtor(cpf="12345678909")
```

### Triagem IBS/CBS do produtor rural

```python
t = api.triagem_ibs_cbs_produtor(
    "529.982.247-25",
    finalidade="compra_de_produtor",  # ou "venda_de_insumo", "cadastro"
)
print(t["nivel"], t["nivel_codigo"], t["forca"])  # ex.: 2 indicios_de_contribuinte moderado
for m in t["motivos"]:
    print(m["texto"], m["base_legal"], m["data_referencia"])
for p in t["pendencias"]:
    print(p["perguntas"])  # o que perguntar ao produtor
print(t["reverificar_em"], t["aviso"])
```

O CPF vai no corpo, nunca na URL. Níveis: 1 `confirmado_pelo_produtor`, 2 `indicios_de_contribuinte`, 3 `indicios_de_nao_contribuinte`, 4 `sem_indicios_suficientes`. Com a `declaracao` do produtor (`DeclaracaoProdutor`, mesmos nomes de campo da API; aceita `date` e `Decimal`), o nível 1 traz `condicao`, `condicao_desde` e `condicao_vigente`. As empresas em `empresas_compativeis` são compatíveis com o produtor, não um vínculo confirmado.

Triagem com evidência datada: não substitui o cadastro oficial. Cobra 20 créditos, mais 1 por empresa do produtor conferida no Simples Nacional (até 3); não cobra quando nada respondeu. Pode levar até 90 s. Limites por conta: 2.000 triagens por dia (`429 LIMITE_DIARIO_TRIAGEM`) e 3 ao mesmo tempo (`429 TRIAGENS_SIMULTANEAS`); esses dois não são repetidos pelo SDK.

## Status da fonte

Uma resposta `200` pode trazer `source_status.status` diferente de `success` (por exemplo, `timeout` quando o órgão não respondeu a tempo). Confira esse campo antes de concluir que o documento não tem registro.

## Erros

```python
from fiscalapi_br import (
    FiscalAPIError, AuthenticationError, InsufficientBalanceError,
    RateLimitError, BadRequestError, ServerError, APIConnectionError,
)

try:
    api.consultar_ie(uf="SP", cnpj="12345678000195")
except AuthenticationError:
    ...  # chave ausente, inválida ou revogada (401/403)
except InsufficientBalanceError as e:
    print(e.consultas_restantes)  # plano ou saldo esgotado (402)
except RateLimitError as e:
    print(e.retry_after)  # limite por minuto do plano (429)
except BadRequestError as e:
    print(e.code, e.message)  # parâmetro ausente ou inválido (400/422)
except FiscalAPIError as e:
    print(e.status_code, e.request_id)  # demais erros; informe o request_id ao suporte
```

## Novas tentativas e timeout

```python
api = FiscalAPI("sua-chave", timeout=200, max_retries=3)
```

- `429`: o SDK espera o tempo do cabeçalho `Retry-After` e tenta de novo (menos `NFSE_HOMOLOG_LIMITE`, o limite mensal de homologação).
- `500`, `502`, `503`, `504` e falhas de rede: novas tentativas com espera exponencial, **só em consultas GET**. POST, PUT, PATCH e DELETE (NF-e, cadastro no monitor, webhook) não são repetidos automaticamente; a exceção é `emitir_nfse` e `substituir_nfse` com `referencia` ou `idempotency_key`, que a API trata sem duplicar.
- Algumas consultas (NF-e, SIGEF) podem levar até 3 minutos; o timeout padrão é 200 s.

## Links

- Documentação: [docs.fiscalapi.com.br](https://docs.fiscalapi.com.br)
- Guias (Excel, Google Sheets, n8n, Make, Power Automate, Python, Node.js, PHP): [docs.fiscalapi.com.br/docs/guias](https://docs.fiscalapi.com.br/docs/guias)
- Especificação OpenAPI: [docs.fiscalapi.com.br/openapi.json](https://docs.fiscalapi.com.br/openapi.json)
- Servidor MCP: [fiscalapi-br/fiscalapi-mcp](https://github.com/fiscalapi-br/fiscalapi-mcp)
- Para desenvolvedores: [fiscalapi.com.br/desenvolvedores](https://fiscalapi.com.br/desenvolvedores/)
- Painel: [app.fiscalapi.com.br](https://app.fiscalapi.com.br)
- Suporte: contato@fiscalapi.com.br

## Licença

MIT
