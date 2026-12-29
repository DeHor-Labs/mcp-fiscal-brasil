"""Schemas para NFSe."""

from datetime import datetime

from pydantic import BaseModel

from ..shared.schemas import BaseResponse


class NFSeResponse(BaseResponse):
    """Dados de uma NFSe consultada."""

    numero: str
    municipio: str
    uf: str
    prestador_cnpj: str | None = None
    prestador_razao_social: str | None = None
    tomador_cnpj_cpf: str | None = None
    tomador_razao_social: str | None = None
    data_emissao: datetime | None = None
    descricao_servico: str | None = None
    valor_servico: float | None = None
    valor_iss: float | None = None
    aliquota_iss: float | None = None
    codigo_municipio_servico: str | None = None
    codigo_cnae: str | None = None
    situacao: str | None = None
    observacoes: str | None = None


class NotaViaDados(BaseModel):
    """Campos selecionados da NFS-e Via (Anexo IV v1.00.05, infNFSeVia).

    Grupo ausente no XML fica nulo, nunca zero.
    """

    situacao: str | None = None
    data_emissao: str | None = None
    data_passagem: str | None = None
    numero: str | None = None
    serie: str | None = None
    chave_substituida: str | None = None
    fornecedor_cnpj: str | None = None
    fornecedor_nome: str | None = None
    codigo_trecho: str | None = None
    nome_trecho: str | None = None
    nome_praca: str | None = None
    municipio_praca: str | None = None
    categoria_veiculo: str | None = None
    placa: str | None = None
    modalidade_pagamento: str | None = None
    valor_servico: float | None = None
    valor_issqn: float | None = None
    cst_ibs_cbs: str | None = None
    classificacao_tributaria: str | None = None
    base_calculo_ibs_cbs: float | None = None
    valor_ibs_uf: float | None = None
    valor_ibs_municipio: float | None = None
    valor_ibs_total: float | None = None
    valor_cbs: float | None = None
    valor_total_com_ibs_cbs: float | None = None


class ManifestacaoViaDados(BaseModel):
    """Manifestação do adquirente (eventos 203202 e 203204). CPF sai mascarado."""

    codigo_evento: str
    resultado: str
    data_evento: str | None = None
    adquirente_documento: str | None = None
    adquirente_nome: str | None = None
    codigo_motivo: str | None = None
    descricao_motivo: str | None = None
    justificativa: str | None = None
