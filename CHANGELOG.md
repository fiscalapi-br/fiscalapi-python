# Changelog

As versões seguem [SemVer](https://semver.org/lang/pt-BR/). Cada tag `vX.Y.Z` publica o pacote no PyPI.

## 0.9.0 (2026-12-21)

- Triagem IBS/CBS do produtor rural: `triagem_ibs_cbs_produtor(cpf, finalidade=, nome=, declaracao=)` (`POST /api/triagem-ibs-cbs-produtor`, CPF no corpo).
- Tipos `DeclaracaoProdutor` e `TriagemProdutorResponse`.
- Sem nova tentativa em `5xx` e falha de rede; o `429` `LIMITE_DIARIO_TRIAGEM` e `TRIAGENS_SIMULTANEAS` não é repetido.

## 0.8.0 (2026-11-30)

- CAR e ONR (Registro de Imóveis):
  - CAR: `consultar_car_imovel`, `consultar_car_entorno`, `consultar_car_entorno_por_geometria`, `consultar_car_demonstrativo`, `consultar_car_matriculas`, `ler_recibo_car` (PDF cru, `application/pdf`, até 5 MB, conferido antes do envio);
  - ONR: `consultar_onr_imovel`, `consultar_onr_entorno`, `consultar_onr_circunscricao`.
- Tipos das respostas (`CarImovelResponse`, `OnrImoveisResponse`, `ReciboCarResponse` etc.).
- Nova tentativa nessas rotas: no máximo 1, só em `503` (com `Retry-After`); o demonstrativo não repete `5xx`; `429` `LIMITE_DIARIO_*` e `CONSULTAS_SIMULTANEAS` nunca são repetidos; falha de rede não é repetida. Os demais métodos não mudam.
- `FiscalAPIError.code` passa a vir também de `detail.title`.

## 0.7.0 (2026-11-22)

- Emissão de NFS-e Nacional (`/api/nfse`):
  - empresas: `criar_empresa_nfse`, `listar_empresas_nfse`, `obter_empresa_nfse`, `atualizar_empresa_nfse`;
  - certificado A1 em multipart: `enviar_certificado_nfse`, `excluir_certificado_nfse`;
  - notas: `emitir_nfse` (com `referencia` ou `idempotency_key`), `obter_nfse`, `listar_nfse` e `iterar_nfse` (cursor), `cancelar_nfse`, `substituir_nfse`, `baixar_xml_nfse`, `baixar_pdf_nfse`;
  - webhook: `configurar_webhook_nfse`, `obter_webhook_nfse`, `remover_webhook_nfse`, `reenviar_webhook_nfse`.
- Tipos da emissão (`NotaNfseIn`, `NotaNfse`, `EmpresaNfse`, `AvisoWebhookNfse` etc.). `Decimal` e `date` no corpo viram texto.
- `verificar_assinatura` vale também para os avisos da emissão (mesmo esquema do Monitor de NF-e).
- `emitir_nfse` e `substituir_nfse` com chave de idempotência são repetidos em falha de rede e `5xx`; o `429` `NFSE_HOMOLOG_LIMITE` não é repetido.

## 0.6.0 (2026-11-21)

- Monitor de NF-e por chave (cadastro, listagem, detalhe e webhook) e `verificar_assinatura`.
