"""Tipos (TypedDict) das respostas mais usadas da FiscalAPI.

As respostas são dicionários comuns; estes tipos servem para autocompletar no
editor e para checagem estática. Campos novos podem aparecer sem aviso — o
SDK não descarta nada do que a API devolve.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any, Dict, List, Literal, Optional, TypedDict, Union

StatusFonte = Literal["success", "error", "timeout", "skipped"]
StatusCertidao = Literal[
    "negativa",
    "positiva",
    "positiva_com_efeitos_de_negativa",
    "nao_contribuinte",
    "sem_certidao",
    "erro",
]


class SourceStatus(TypedDict, total=False):
    status: StatusFonte
    error_code: str
    error_message: str


class CnaeSecundario(TypedDict, total=False):
    codigo: str
    descricao: str


class InscricaoEstadual(TypedDict, total=False):
    inscricao_estadual: str
    razao_social: str
    nome_fantasia: str
    situacao_ie: str
    uf_ie: str
    tipo_ie: str
    logradouro: str
    complemento: str
    bairro: str
    numero: str
    municipio: str
    municipio_ibge: str
    cep: str
    regime_pagamento: str
    data_situacao: str
    situacao_contribuinte: str
    data_inicio_atividade: str
    cnae_codigo: str
    cnae_descricao: str
    regime_apuracao_icms: str
    situacao_nfe: str
    cpf_cnpj: str
    situacao_cadastral: str
    cnaes_secundarios: Optional[List[CnaeSecundario]]


class ConsultaIEResponse(TypedDict, total=False):
    request_id: str
    document: str
    document_type: str
    uf: str
    cached: bool
    results: List[InscricaoEstadual]


class IEPorUF(TypedDict, total=False):
    uf: str
    source_status: SourceStatus
    results: List[InscricaoEstadual]


class ConsultaIETodosResponse(TypedDict, total=False):
    request_id: str
    document: str
    document_type: str
    cached_ufs: List[str]
    results: List[IEPorUF]
    complete: bool


class RegimeTributarioLinha(TypedDict, total=False):
    ano: int
    forma_de_tributacao: str
    quantidade_de_escrituracoes: Optional[int]
    cnpj_da_scp: Optional[str]


class EnquadramentoTributario(TypedDict, total=False):
    irpj: Optional[str]
    ano_calendario: Optional[int]
    fonte: Optional[Literal["base_mensal", "ecf"]]
    produtor_rural_pf: Optional[bool]


class CNPJResult(TypedDict, total=False):
    razao_social: str
    nome_fantasia: str
    situacao_cadastral: str
    data_situacao_cadastral: str
    cnae_principal_codigo: str
    cnae_principal_descricao: str
    cnaes_secundarios: List[dict]
    natureza_juridica: str
    capital_social: str
    endereco: dict
    qsa: List[dict]
    porte: str
    regime_tributario: Optional[List[RegimeTributarioLinha]]
    enquadramento_tributario: Optional[EnquadramentoTributario]


class CNPJResponse(TypedDict, total=False):
    request_id: str
    cnpj: str
    cached: bool
    source_status: SourceStatus
    result: Optional[CNPJResult]


class Certidao(TypedDict, total=False):
    status: StatusCertidao
    status_raw: str
    validade: str
    validade_iso: str
    emissao: str
    emissao_iso: str
    protocolo: str
    pdf_base64: str
    url_verificacao: str
    codigo_autenticacao: str


class CNDResponse(TypedDict, total=False):
    request_id: str
    document: str
    document_type: str
    uf: str
    cached: bool
    source_status: SourceStatus
    result: Optional[Certidao]


class CNDPorUF(TypedDict, total=False):
    uf: str
    source_status: SourceStatus
    result: Optional[Certidao]


class CNDTodosResponse(TypedDict, total=False):
    request_id: str
    document: str
    document_type: str
    results: List[CNDPorUF]


class CertidaoFederal(Certidao, total=False):
    tipo: Literal["cndt", "cnd_federal", "crf_fgts"]
    orgao: str
    modo: Literal["consulta", "emissao"]


class CertidaoFederalResponse(TypedDict, total=False):
    request_id: str
    document: str
    document_type: str
    cached: bool
    source_status: SourceStatus
    result: Optional[CertidaoFederal]


class CertidoesTodasResponse(TypedDict, total=False):
    request_id: str
    document: str
    document_type: str
    cnd_estaduais: Optional[CNDTodosResponse]
    certidoes_federais: List[CertidaoFederalResponse]


class NfeXmlResultado(TypedDict, total=False):
    chave: str
    status: str
    cstat: str
    mensagem: str
    from_cache: bool
    manifestacao: Optional[str]
    xml: Optional[str]


class NfeXmlResponse(TypedDict, total=False):
    request_id: str
    total: int
    com_dado: int
    creditos_cobrados: int
    resultados: List[NfeXmlResultado]


class CteXmlResponse(TypedDict, total=False):
    request_id: str
    chave: str
    status: Literal["ok", "nao_autorizado", "nao_encontrado", "erro"]
    xml: Optional[str]  # cteProc completo, só com status "ok"
    mensagem: str
    creditos_cobrados: int


# Triagem IBS/CBS do produtor rural (POST /api/triagem-ibs-cbs-produtor).
FinalidadeTriagem = Literal["compra_de_produtor", "venda_de_insumo", "cadastro"]
ForcaTriagem = Literal["forte", "moderado", "fraco", "nenhum"]
CondicaoIbsCbs = Literal["contribuinte", "nao_contribuinte", "nao_contribuinte_nas_operacoes_de_integracao"]
RegimeIbsCbs = Literal["regular", "regular_futuro", "simples_das", "nao_consultado", "fora_do_simples"]


class _DeclaracaoProdutorObrigatoria(TypedDict):
    modelo_versao: str  # versão do modelo de declaração que o produtor assinou (texto livre)
    data: Union[str, date]  # data em que o produtor assinou; não pode estar no futuro
    ano: int  # ano-calendário declarado (2026 em diante); vale até 31/12 desse ano
    optou: bool  # pediu a opção pelo regime regular do IBS e da CBS (LC 214/2025, art. 165)
    receita_2024_acima_do_limite: bool  # receita de 2024 igual ou maior que R$ 3,6 milhões
    # Receita do ano até a data, em reais: todas as inscrições estaduais e as empresas
    # agropecuárias de que é sócio, sem integração, bens usados na produção e terra nua.
    acumulado_ano: Union[Decimal, str, int, float]
    integracao: bool  # tem contrato de integração com agroindústria
    tem_cnpj_pf: bool  # tem CNPJ de produtor rural pessoa física


class DeclaracaoProdutor(_DeclaracaoProdutorObrigatoria, total=False):
    """Declaração do produtor. Campo desconhecido é recusado (422 ``PAYLOAD_INVALIDO``)."""

    data_pedido_opcao: Optional[Union[str, date]]  # a opção vale do 1º dia do mês seguinte
    inicio_atividade: Optional[Union[str, date]]  # se no ano, o limite fica proporcional aos meses
    cnpjs_declarados: List[str]  # CNPJs (ou raízes de 8 dígitos) somados na receita, até 100
    mes_do_excesso: Optional[Union[str, date]]  # 1º dia do mês em que o ano passou de 120% do limite
    acumulado_ano_anterior: Optional[Union[Decimal, str, int, float]]  # exigida a partir de 2027
    mes_do_excesso_anterior: Optional[Union[str, date]]


class MotivoTriagem(TypedDict, total=False):
    codigo: str
    texto: str
    base_legal: str
    forca: ForcaTriagem
    data_referencia: str
    consultado_em: str


class PendenciaTriagem(TypedDict, total=False):
    codigo: str
    perguntas: List[str]  # o que perguntar ao produtor


class InscricaoTriagem(TypedDict, total=False):
    uf: str
    inscricao_estadual: str
    situacao: Literal["ativa", "inativa"]
    inicio_atividade: Optional[str]


class EmpresaCompativelTriagem(TypedDict, total=False):
    cnpj: str
    razao_social: str
    situacao: str
    regime_ibs_cbs: Optional[RegimeIbsCbs]
    regime_ibs_cbs_desde: Optional[str]


class TriagemProdutorResponse(TypedDict, total=False):
    nivel: Literal[1, 2, 3, 4]
    nivel_codigo: Literal[
        "confirmado_pelo_produtor",
        "indicios_de_contribuinte",
        "indicios_de_nao_contribuinte",
        "sem_indicios_suficientes",
    ]
    condicao: Optional[CondicaoIbsCbs]  # condição apurada no nível 1; pode começar no futuro
    condicao_desde: Optional[str]
    condicao_vigente: Optional[CondicaoIbsCbs]  # a que vale no dia da triagem (nível 1)
    forca: ForcaTriagem
    motivos: List[MotivoTriagem]
    pendencias: List[PendenciaTriagem]
    reverificar_em: str  # quando vale fazer a triagem de novo
    aviso: str  # "Triagem com evidência datada. Não substitui o cadastro oficial."
    evidencia_id: str  # identificador do conjunto de evidências, para guardar com a decisão
    consultado_em: str
    inscricoes: List[InscricaoTriagem]
    empresas_compativeis: List[EmpresaCompativelTriagem]  # compatíveis com o produtor, não vínculo confirmado
    cnpj_produtor_pf_compativel: List[str]


# DIFAL de saída (Beta). Só "paga" quita; sem_guia_no_portal,
# pendente_pagamento e geracao_rejeitada somam em valor_em_aberto, menos em
# DF, GO e MT: lá a guia é emitida no sistema da SEFAZ e sem_guia_no_portal
# soma em valor_a_conferir.
SituacaoGuiaDifal = Literal[
    "sem_guia_no_portal",
    "pendente_pagamento",
    "paga",
    "geracao_rejeitada",
    "aguardando_processamento",
    "substituida",
    "guia_gerada",
    "nao_se_aplica",
    "desconhecida",
]
# ok é cobrada; parcial, erro e nao_consultada não são.
StatusUfDifal = Literal["ok", "parcial", "erro", "nao_consultada"]


class NotaDifal(TypedDict, total=False):
    serie: str
    numero: str
    data_emissao: Optional[str]  # AAAA-MM-DD
    vencimento: Optional[str]  # vencimento do imposto, AAAA-MM-DD
    destinatario: str
    uf_destino: str
    valor_total: Optional[float]
    valor_difal: Optional[float]
    valor_fcp: Optional[float]
    situacao_guia_difal: SituacaoGuiaDifal
    situacao_guia_fcp: SituacaoGuiaDifal
    em_aberto: bool  # sem guia no portal (menos em DF, GO e MT), guia pendente ou rejeitada
    valor_em_aberto: float
    a_conferir: bool  # guia sem pagamento confirmado ou, em DF, GO e MT, sem guia no portal; fora do em aberto
    valor_a_conferir: float


class GuiaDifal(TypedDict, total=False):
    numero: str
    vencimento_imposto: Optional[str]
    data_limite_pagamento: Optional[str]
    uf: str
    tributo: str
    valor: Optional[float]
    situacao: Optional[str]  # paga | pendente_pagamento | geracao_rejeitada | aguardando_processamento | substituida


class UfDifalResultado(TypedDict, total=False):
    uf: str
    status: StatusUfDifal
    mensagem: str
    total_documentos: int
    valor_difal: float
    valor_fcp: float
    valor_em_aberto: float
    notas_em_aberto: int
    valor_a_conferir: float
    notas_a_conferir: int
    notas: List[NotaDifal]
    guias: List[GuiaDifal]


class DifalSaidaResponse(TypedDict, total=False):
    request_id: str
    fonte: str
    emitente_tipo: str  # CNPJ ou CPF do titular do certificado
    emitente_documento: str
    competencia: str  # AAAA-MM
    periodo_inicio: str
    periodo_fim: str
    total_documentos: int
    valor_difal: float
    valor_fcp: float
    valor_em_aberto: float
    notas_em_aberto: int
    valor_a_conferir: float
    notas_a_conferir: int
    completo: bool  # True só quando todas as UFs pedidas vieram "ok"
    ufs: List[UfDifalResultado]
    avisos: List[str]
    creditos_cobrados: int  # 1 por UF "ok"


class SigefParcela(TypedDict, total=False):
    parcel_id: str
    codigo_parcela: str
    denominacao: str
    area_ha: float
    municipio: str
    uf: str
    codigo_ibge: str
    detentor: str
    matricula: str
    cns: str
    status: str
    data_certificacao: str
    natureza: str
    codigo_sncr: str
    cartorio: str
    geometria_wkt: str
    vertices: List[dict]
    confrontantes: List[dict]


class SigefResult(TypedDict, total=False):
    total_parcelas: int
    area_total_ha: float
    parcelas: List[SigefParcela]


class SigefResponse(TypedDict, total=False):
    request_id: str
    document: str
    document_type: str
    cached: bool
    source_status: SourceStatus
    result: Optional[SigefResult]


class SigefParcelaResponse(TypedDict, total=False):
    request_id: str
    parcel_id: str
    cached: bool
    consultado_em: str
    completo: bool
    avisos: List[str]
    source_status: SourceStatus
    result: Optional[SigefParcela]


class CnirResponse(TypedDict, total=False):
    request_id: str
    document: str
    document_type: str
    source_status: SourceStatus
    pessoa_fisica: Optional[dict]
    pessoa_juridica: Optional[dict]
    imoveis_cafir: List[dict]
    total_imoveis: int
    total_imoveis_ativos: int


class PerfilProdutorResponse(TypedDict, total=False):
    request_id: str
    document: str
    receita_federal: Optional[CNPJResponse]
    inscricoes_estaduais: Optional[ConsultaIETodosResponse]
    cnd_estaduais: Optional[CNDTodosResponse]
    certidoes_federais: List[CertidaoFederalResponse]
    cnir: Optional[CnirResponse]


class SimplesNacionalEventoFuturo(TypedDict, total=False):
    regime: str
    descricao: str
    data_efeito: str


class SimplesNacionalPeriodoAnterior(TypedDict, total=False):
    data_inicial: str
    data_final: str
    detalhamento: str


class SimplesNacionalMaisInfo(TypedDict, total=False):
    opcoes_periodos_anteriores: str
    opcoes_periodos_anteriores_lista: List[SimplesNacionalPeriodoAnterior]
    enquadramentos_simei_periodos_anteriores: str
    enquadramentos_simei_periodos_anteriores_lista: List[SimplesNacionalPeriodoAnterior]
    eventos_futuros_simples: str
    eventos_futuros_simei: str
    mei_tac: str


class SimplesNacionalResponse(TypedDict, total=False):
    request_id: str
    cnpj: str
    cnpj_matriz: str  # para filiais, a situação é a da matriz
    nome_empresarial: str
    data_consulta: str
    situacao_simples: str
    optante_simples: bool
    data_opcao_simples: Optional[str]
    situacao_simei: str
    enquadrado_simei: bool
    regime_regular_ibs: str
    regime_regular_cbs: str
    eventos_futuros: List[SimplesNacionalEventoFuturo]
    mais_info: Optional[SimplesNacionalMaisInfo]
    cached: bool


class NfseEndereco(TypedDict, total=False):
    logradouro: Optional[str]
    numero: Optional[str]
    complemento: Optional[str]
    bairro: Optional[str]
    cep: Optional[str]
    municipio: Optional[str]
    uf: Optional[str]


class NfseEmitente(TypedDict, total=False):
    razao_social: Optional[str]
    cpf_cnpj: Optional[str]
    inscricao_municipal: Optional[str]
    situacao_simples_nacional: Optional[str]
    regime_especial_tributacao: Optional[str]
    endereco: Optional[NfseEndereco]


class NfsePessoa(TypedDict, total=False):
    cpf_cnpj: Optional[str]
    inscricao_municipal: Optional[str]
    nome: Optional[str]


class NfseServico(TypedDict, total=False):
    pais: Optional[str]
    municipio: Optional[str]
    codigo_tributacao_nacional: Optional[str]
    descricao_codigo: Optional[str]
    item_nbs: Optional[str]
    descricao: Optional[str]


class NfseTributacaoMunicipal(TypedDict, total=False):
    tributacao_issqn: Optional[str]
    municipio_incidencia: Optional[str]
    valor_servico: Optional[float]
    desconto_incondicionado: Optional[float]
    deducoes: Optional[float]
    beneficio_municipal: Optional[float]
    base_calculo: Optional[float]
    aliquota: Optional[float]  # percentual (2.5 = 2,5%)
    valor_issqn: Optional[float]
    retencao: Optional[str]


class NfseTributacaoFederal(TypedDict, total=False):
    situacao_pis_cofins: Optional[str]
    base_calculo_pis_cofins: Optional[float]
    aliquota_pis: Optional[float]
    valor_pis: Optional[float]
    aliquota_cofins: Optional[float]
    valor_cofins: Optional[float]
    irrf: Optional[float]
    contribuicoes_sociais_retidas: Optional[float]
    contribuicao_previdenciaria_retida: Optional[float]


class NfseResponse(TypedDict, total=False):
    request_id: str
    chave: str
    numero_nfse: Optional[str]
    codigo_municipio_emissor: Optional[str]
    data_geracao: Optional[str]
    versao: Optional[str]
    dps: Optional[dict]
    situacao: Optional[dict]  # codigo/descricao; não indica cancelamento
    emitente: Optional[NfseEmitente]
    tomador: Optional[NfsePessoa]
    intermediario: Optional[NfsePessoa]
    servico: Optional[NfseServico]
    tributacao_municipal: Optional[NfseTributacaoMunicipal]
    tributacao_federal: Optional[NfseTributacaoFederal]
    total_tributos: List[dict]
    informacoes_complementares: Optional[str]
    ambiente_gerador: Optional[str]
    cached: bool
    danfse_pdf_base64: Optional[str]  # só com danfse=True
    aviso: Optional[str]


# ---------------------------------------------------------- Monitor de NF-e

StatusMonitorNfe = Literal[
    "autorizada",
    "autorizada_fora_prazo",
    "denegada",
    "cancelada",
    "cancelada_fora_prazo",
    "nao_encontrada",
    "chave_divergente",
]


class ChaveParaMonitorar(TypedDict, total=False):
    chave: str
    status_conhecido: StatusMonitorNfe  # padrão "autorizada"


class ResultadoCadastroMonitor(TypedDict, total=False):
    chave: str
    situacao: Literal["aceita", "ja_monitorada", "invalida"]
    motivo: Optional[str]
    encerra_em: Optional[str]


class CadastroMonitorResponse(TypedDict, total=False):
    resultados: List[ResultadoCadastroMonitor]
    aceitas: int
    valor_cobrado: str  # em reais, ex.: "0,03"


class RemoverMonitorResponse(TypedDict, total=False):
    removidas: int
    nao_encontradas: List[str]


class EventoNfeMonitorada(TypedDict, total=False):
    tipo: Literal["cancelamento", "carta_correcao", "epec", "outro"]
    codigo: str
    sequencia: int
    protocolo: Optional[str]
    registrado_em: Optional[str]
    texto: Optional[str]


class ChaveMonitorada(TypedDict, total=False):
    chave: str
    status: Optional[StatusMonitorNfe]
    ativo: bool
    criada_em: str
    encerra_em: str
    encerrada_em: Optional[str]
    motivo_encerramento: Optional[str]
    ultima_verificacao_em: Optional[str]
    proxima_verificacao_em: Optional[str]
    atualizada_em: str
    entregas_falhas: int


class EntregaFalhaMonitor(TypedDict, total=False):
    id: str
    tipo: str
    criada_em: str
    tentativas: int
    ultimo_erro: Optional[str]


class ChaveMonitoradaDetalhe(ChaveMonitorada, total=False):
    eventos: List[EventoNfeMonitorada]
    entregas_que_falharam: List[EntregaFalhaMonitor]


class ListaChavesMonitoradas(TypedDict, total=False):
    itens: List[ChaveMonitorada]
    proximo_cursor: Optional[str]


class WebhookMonitorCriado(TypedDict, total=False):
    url: str
    segredo: str  # mostrado só aqui: guarde-o


class WebhookMonitorAtual(TypedDict, total=False):
    url: str
    ativo: bool
    falhando_desde: Optional[str]


class SegredoWebhookRotacionado(TypedDict, total=False):
    segredo: str
    anterior_valido_ate: str


class TesteWebhookEnfileirado(TypedDict, total=False):
    id: str
    estado: Literal["pendente"]


# --------------------------------------------------------- Emissão de NFS-e

AmbienteNfse = Literal["homologacao", "producao"]
StatusNotaNfse = Literal[
    "pendente",
    "processando",
    "autorizada",
    "rejeitada",
    "cancelando",
    "cancelada",
    "substituida",
]
EventoWebhookNfse = Literal["autorizada", "rejeitada", "cancelada", "substituida", "cancelamento_recusado"]
PresetNfse = Literal["simples_servico", "regime_normal_servico", "locacao_bem_movel"]
# Valores decimais: str ("1500.00"), Decimal ou número. O SDK serializa Decimal como texto.
DecimalNfse = Union[str, int, float, Decimal]


class _RegimeNfseObrigatorio(TypedDict):
    op_simp_nac: Literal[1, 2, 3]  # 1 não optante, 2 MEI, 3 ME/EPP


class RegimeNfse(_RegimeNfseObrigatorio, total=False):
    reg_ap_trib_sn: Optional[Literal[1, 2, 3]]  # só para ME/EPP, e obrigatório nele
    reg_esp_trib: Literal[0, 1, 2, 3, 4, 5, 6, 9]  # padrão 0 (nenhum)
    reg_ap_ibscbs_sn: Optional[Literal[1, 2, 3]]


class _EmpresaNfseInObrigatorio(TypedDict):
    cnpj: str
    razao_social: str
    cod_mun_ibge: str  # IBGE, 7 dígitos
    regime: RegimeNfse
    serie: str  # 00001 a 49999


class EmpresaNfseIn(_EmpresaNfseInObrigatorio, total=False):
    im: Optional[str]
    primeiro_ndps_producao: Optional[int]
    auth_modo: Literal["certificado"]
    certificado_id: Optional[str]


class EmpresaNfsePatch(TypedDict, total=False):
    """Mande só o que muda. ``{"ativa": False}`` desliga; ``{"ativa": True}`` religa."""

    razao_social: str
    im: Optional[str]
    cod_mun_ibge: str
    regime: RegimeNfse
    ativa: bool


class AvisoValidacaoNfse(TypedDict, total=False):
    codigo: str
    campo: str
    mensagem: str


class RegimeNfseOut(TypedDict, total=False):
    op_simp_nac: int
    reg_ap_trib_sn: Optional[int]
    reg_esp_trib: int
    reg_ap_ibscbs_sn: Optional[int]


class EmpresaNfse(TypedDict, total=False):
    id: str
    cnpj: str
    razao_social: str
    im: Optional[str]
    cod_mun_ibge: str
    regime: RegimeNfseOut
    auth_modo: str
    certificado_id: Optional[str]
    serie: str
    proximo_ndps_producao: int
    proximo_ndps_homologacao: int
    ativa: bool
    verificada: bool  # só empresa verificada emite em produção
    verificada_em: Optional[str]
    convenio_ok: Optional[bool]  # None: não deu para confirmar
    avisos: List[AvisoValidacaoNfse]
    created_at: Optional[str]
    updated_at: Optional[str]


class CertificadoNfse(TypedDict, total=False):
    id: str
    cnpj_raiz: str
    titular_cnpj: str
    fingerprint: str
    valido_ate: str
    created_at: Optional[str]


class EnderecoNacionalNfse(TypedDict, total=False):
    cep: str
    cod_mun_ibge: str
    logradouro: str
    numero: Optional[str]
    complemento: Optional[str]
    bairro: Optional[str]


class EnderecoExteriorNfse(TypedDict, total=False):
    cod_pais: str
    cod_postal: str
    cidade: str
    estado_provincia: str
    logradouro: str
    numero: Optional[str]
    complemento: Optional[str]
    bairro: Optional[str]


class TomadorNfse(TypedDict, total=False):
    tipo: Literal["cpf", "cnpj", "estrangeiro", "nao_identificado"]
    documento: Optional[str]
    nome: Optional[str]
    email: Optional[str]
    endereco: Optional[EnderecoNacionalNfse]
    endereco_ext: Optional[EnderecoExteriorNfse]
    nif: Optional[str]
    motivo_sem_nif: Optional[Literal[1, 2]]


class DestinatarioNfse(TypedDict, total=False):
    tipo: Literal["cpf", "cnpj"]
    documento: str
    nome: str
    endereco: EnderecoNacionalNfse


class ServicoNfse(TypedDict, total=False):
    codigo_tributacao_nacional: str  # 01.07.01 ou 010701
    descricao: str
    codigo_nbs: Optional[str]
    codigo_atividade_sn: Optional[str]
    cod_mun_prestacao: Optional[str]


class IssNfse(TypedDict, total=False):
    tributacao: Literal[1, 2, 3, 4]
    retido: bool
    aliquota: Optional[DecimalNfse]


class TributosAproximadosNfse(TypedDict):
    federal: DecimalNfse
    estadual: DecimalNfse
    municipal: DecimalNfse


class ValoresNfse(TypedDict, total=False):
    valor_servico: DecimalNfse
    desconto_incondicionado: DecimalNfse
    iss: Optional[IssNfse]
    percentual_tributos_aproximado: Optional[DecimalNfse]  # ME/EPP
    tributos_aproximados: Optional[TributosAproximadosNfse]  # não optante


class IbsCbsNfse(TypedDict, total=False):
    cclass_trib: Optional[str]
    cst: Optional[str]
    cind_op: Optional[str]
    ind_final: Optional[Literal[0, 1]]
    tp_oper: Optional[int]


class BemMovelNfse(TypedDict):
    ncm: str
    descricao: str
    quantidade: int


class DadosNotaNfse(TypedDict, total=False):
    competencia: str  # AAAA-MM-DD (date também é aceito)
    tomador: TomadorNfse
    destinatario: Optional[DestinatarioNfse]
    servico: ServicoNfse
    valores: ValoresNfse
    ibs_cbs: Optional[IbsCbsNfse]
    bens_moveis: List[BemMovelNfse]
    codigo_interno: Optional[str]


class NotaNfseIn(DadosNotaNfse, total=False):
    """Corpo de ``POST /api/nfse/notas``. ``referencia`` é obrigatória em produção."""

    empresa_id: str
    ambiente: AmbienteNfse
    referencia: Optional[str]
    preset: Optional[PresetNfse]


class SubstituicaoNfseIn(DadosNotaNfse, total=False):
    """Corpo de ``POST /api/nfse/notas/{id}/substituicao``. Empresa e ambiente vêm da original."""

    referencia: Optional[str]  # da nota NOVA
    motivo: Literal["01", "02", "03", "04", "05", "99"]
    justificativa: Optional[str]  # 15 a 255; obrigatória com motivo 99


class ErroNotaNfse(TypedDict, total=False):
    codigo: str
    descricao: str


class NotaNfse(TypedDict, total=False):
    id: str
    status: StatusNotaNfse
    ambiente: AmbienteNfse
    referencia: Optional[str]
    empresa_id: str
    dps_id: str
    chave_acesso: Optional[str]
    numero_nfse: Optional[str]
    erros: Optional[List[ErroNotaNfse]]
    erro_codigo: Optional[str]
    avisos: List[AvisoValidacaoNfse]
    autorizada_em: Optional[str]
    cancelada_em: Optional[str]
    substitui_id: Optional[str]
    substituida_por_id: Optional[str]
    created_at: Optional[str]
    updated_at: Optional[str]


class PaginaNotasNfse(TypedDict, total=False):
    itens: List[NotaNfse]
    proximo: Optional[str]  # None no fim


class WebhookNfse(TypedDict, total=False):
    url: Optional[str]
    ativo: bool
    segredo_final: Optional[str]
    eventos: List[EventoWebhookNfse]


class WebhookNfseConfigurado(WebhookNfse, total=False):
    segredo: Optional[str]  # só no primeiro cadastro: guarde-o


class ReenvioWebhookNfse(TypedDict, total=False):
    reenfileiradas: int


class AvisoWebhookNfse(NotaNfse, total=False):
    """Corpo do aviso do webhook da emissão: a nota no momento do evento."""

    evento: EventoWebhookNfse


# ------------------------------------------------------------ CAR e ONR

GeoJsonGeometria = Dict[str, Any]


class CarImovel(TypedDict, total=False):
    codigo: str
    status: Optional[str]
    condicao: Optional[str]
    tipo: Optional[str]
    area_ha: Optional[float]
    modulos_fiscais: Optional[float]
    uf: Optional[str]
    municipio: Optional[str]
    cod_municipio_ibge: Optional[str]
    data_cadastro: Optional[str]
    # None com geometria_saida="nenhuma" (exceto na busca por polígono)
    vertices: Optional[int]
    geometria: Optional[GeoJsonGeometria]
    # True no CAR de referência do entorno por código
    referencia: bool


class CarImovelResponse(TypedDict, total=False):
    request_id: str
    consultado_em: str
    source_status: SourceStatus
    cached: bool
    # None quando a fonte está fora: confira source_status antes de tratar como "não encontrado"
    encontrado: Optional[bool]
    imovel: Optional[CarImovel]


class CarEntornoResponse(TypedDict, total=False):
    request_id: str
    consultado_em: str
    source_status: SourceStatus
    encontrado: Optional[bool]
    recorte: Optional[List[float]]
    pagina: int
    tem_mais: bool
    imoveis: List[CarImovel]


class RestricaoCar(TypedDict, total=False):
    descricao: str
    data: Optional[str]


class DemonstrativoCar(TypedDict, total=False):
    codigo: str
    status: Optional[str]
    condicao: Optional[str]
    data_registro: Optional[str]
    data_retificacao: Optional[str]
    data_analise: Optional[str]
    houve_retificacao: Optional[bool]
    aderiu_pra: Optional[bool]
    condicao_pra: Optional[str]
    modulos_fiscais: Optional[float]
    area_ha: Optional[float]
    centroide: Optional[Dict[str, float]]
    municipio: Optional[str]
    uf: Optional[str]
    # áreas declaradas em hectares (area_app, area_rl_declarada, area_vegetacao_nativa etc.)
    areas: Dict[str, Union[float, str, None]]
    restricoes: List[RestricaoCar]
    tem_ti: Optional[bool]
    tem_tq: Optional[bool]


class DemonstrativoCarResponse(TypedDict, total=False):
    request_id: str
    consultado_em: str
    source_status: SourceStatus
    cached: bool
    encontrado: Optional[bool]
    demonstrativo: Optional[DemonstrativoCar]


class MatriculaCandidata(TypedDict, total=False):
    matricula: str
    cns: Optional[str]
    cartorio: Optional[str]
    cnm: Optional[str]
    origem: Literal["registro", "sigef"]
    tipo: Literal["vinculada_no_registro", "sobreposicao_registral"]
    fracao_do_car: float
    fracao_da_matricula: float
    parcela_sigef: Optional[str]


class MatriculasCarResponse(TypedDict, total=False):
    request_id: str
    consultado_em: str
    source_status: SourceStatus
    cached: bool
    codigo_car: str
    encontrado: Optional[bool]
    vinculadas: List[MatriculaCandidata]
    # sobreposição registral não é a matrícula declarada no CAR (essa só consta no recibo)
    sobreposicao: List[MatriculaCandidata]
    sobreposicao_truncada: bool
    aviso: str


class MatriculaDeclarada(TypedDict, total=False):
    numero: str
    numero_normalizado: str
    data: Optional[str]
    livro: Optional[str]
    folha: Optional[str]
    municipio_cartorio: Optional[str]


class ConferenciaRecibo(TypedDict, total=False):
    car_na_base: Optional[bool]
    area_confere: Optional[bool]
    status_na_base: Optional[str]


class ReciboCarResponse(TypedDict, total=False):
    request_id: str
    consultado_em: str
    source_status: SourceStatus
    codigo_car: str
    nome_imovel: Optional[str]
    municipio: Optional[str]
    uf: Optional[str]
    area_ha: Optional[float]
    modulos_fiscais: Optional[float]
    data_cadastro: Optional[str]
    matriculas: List[MatriculaDeclarada]
    conferencia: ConferenciaRecibo


class ImovelOnr(TypedDict, total=False):
    matricula: Optional[str]
    cns: Optional[str]
    cnm: Optional[str]
    cartorio: Optional[str]
    municipio: Optional[str]
    nome_imovel: Optional[str]
    situacao: Optional[str]
    area_ha: Optional[float]
    perimetro_m: Optional[float]
    origem: Literal["registro", "sigef"]
    parcela_sigef: Optional[str]
    geometria: Optional[GeoJsonGeometria]
    precisao_geometria: Literal["completa", "aproximada_10m"]


class OnrImoveisResponse(TypedDict, total=False):
    request_id: str
    consultado_em: str
    source_status: SourceStatus
    cached: bool
    total: int
    imoveis: List[ImovelOnr]


class OnrEntornoResponse(TypedDict, total=False):
    request_id: str
    consultado_em: str
    source_status: SourceStatus
    total: int
    truncado: bool
    imoveis: List[ImovelOnr]


class CircunscricaoOnr(TypedDict, total=False):
    cns: str
    cartorio: str
    uf: Optional[str]
    comarca: Optional[str]
    abrangencia: Optional[str]
    exata: bool


class CircunscricaoResponse(TypedDict, total=False):
    request_id: str
    consultado_em: str
    source_status: SourceStatus
    circunscricoes: List[CircunscricaoOnr]
