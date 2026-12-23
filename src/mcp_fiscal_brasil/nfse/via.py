"""Leitura offline do XML da NFS-e Via (pedágio) e da manifestação do adquirente.

Fonte: Anexo IV - Leiautes RN ADN SNNFSeVia v1.00.05, Portal da NFS-e.
https://www.gov.br/nfse/pt-br/nfs-e-via/documentacao-tecnica/manuais-e-anexos

Os elementos são buscados pelo nome local porque o leiaute publicado não informa
o namespace. A assinatura digital não é validada e nada é consultado no ADN.
"""

from __future__ import annotations

import re

from lxml import etree
from pydantic import Field

from .._core.errors import FiscalValidationError
from ..shared.schemas import BaseResponse
from ..shared.validators import validate_cnpj_qualquer
from ..shared.xml_utils import parse_xml
from .schemas import ManifestacaoViaDados, NotaViaDados

TAMANHO_MAXIMO_BYTES = 1024 * 1024  # uma nota ou evento ocupa poucos KB
TAMANHO_BASE_CHAVE = 49
PESO_MINIMO = 2
QUANTIDADE_PESOS = 8  # pesos de 2 a 9
MODULO = 11
CNPJ_NA_CHAVE = slice(8, 22)
SEQUENCIA_MANIFESTACAO = "001"
MOTIVO_OUTROS = "99"
TIPO_CPF = "1"

EVENTO_ACEITE = "203202"
EVENTO_REJEICAO = "203204"
RESULTADOS = {EVENTO_ACEITE: "aceite", EVENTO_REJEICAO: "rejeicao"}

# Códigos do Anexo IV. Descrições do Anexo VI v1.02, p. 8.
MOTIVOS_REJEICAO = {
    "1": "NFS-e Via em duplicidade",
    "2": "Não ocorrência da passagem do veículo",
    "3": "Divergência na data da passagem do veículo",
    "4": "Divergência na categoria do veículo",
    "5": "Divergência na placa do veículo",
    "6": "Divergência no valor do serviço",
    "7": "Divergência no modo de pagamento",
    "8": "Divergência no valor das deduções",
    MOTIVO_OUTROS: "Outros motivos",
}

_BASE_CHAVE_RE = re.compile(r"[0-9A-Z]{49}")
_CHAVE_RE = re.compile(r"[0-9A-Z]{49}[0-9]")
# Até 15 dígitos com 2 decimais (1-15V2), faixa que o float representa sem perder centavos.
_VALOR_RE = re.compile(r"[0-9]{1,13}(\.[0-9]{1,2})?")
_CPF_NO_TEXTO_RE = re.compile(r"(?<!\d)\d{3}[.\-/\s]*\d{3}[.\-/\s]*\d{3}[.\-/\s]*\d{2}(?!\d)")
_DECLARACAO_XML_RE = re.compile(r"^\s*<\?xml[^>]*\?>")


class NFSeViaResponse(BaseResponse):
    """Documento da NFS-e Via lido a partir do XML."""

    tipo_documento: str = Field(description="'nota' ou 'manifestacao'")
    chave_acesso: str
    chave_valida: bool = Field(description="Formato e dígito verificador (módulo 11) conferem")
    ambiente: str | None = Field(default=None, description="1 produção, 2 homologação")
    assinatura_presente: bool = Field(
        description="Há SignatureValue preenchido. A assinatura não é validada."
    )
    nota: NotaViaDados | None = None
    manifestacao: ManifestacaoViaDados | None = None
    avisos: list[str] = Field(default_factory=list)


def calcular_dv_chave_via(base: str) -> str:
    """Calcula o dígito verificador dos 49 primeiros caracteres da chave.

    Regra 1100 do Anexo IV: valor = ASCII - 48, pesos de 2 a 9 da direita para a
    esquerda, resto 0 ou 1 resulta em dígito 0.
    """
    if not _BASE_CHAVE_RE.fullmatch(base):
        raise FiscalValidationError(
            f"A base da chave deve ter {TAMANHO_BASE_CHAVE} dígitos ou letras maiúsculas.",
            field="chave_acesso",
            value=base,
        )
    soma = sum(
        (ord(caractere) - ord("0")) * (PESO_MINIMO + indice % QUANTIDADE_PESOS)
        for indice, caractere in enumerate(reversed(base))
    )
    resto = soma % MODULO
    return "0" if resto in (0, 1) else str(MODULO - resto)


def _nome(elemento: etree._Element) -> str:
    return etree.QName(elemento).localname if isinstance(elemento.tag, str) else ""


def _filho(elemento: etree._Element | None, caminho: str) -> etree._Element | None:
    atual = elemento
    for nome in caminho.split("/"):
        if atual is None:
            return None
        atual = next((filho for filho in atual if _nome(filho) == nome), None)
    return atual


def _texto(elemento: etree._Element | None, caminho: str) -> str | None:
    achado = _filho(elemento, caminho)
    if achado is None or achado.text is None:
        return None
    return achado.text.strip() or None


def _valor(elemento: etree._Element | None, caminho: str, avisos: list[str]) -> float | None:
    if _filho(elemento, caminho) is None:
        return None
    texto = _texto(elemento, caminho)
    if texto is None or not _VALOR_RE.fullmatch(texto):
        avisos.append(f"Valor ilegível em {caminho}. O campo ficou nulo.")
        return None
    return float(texto)


def _identificador(elemento: etree._Element) -> str:
    """Lê o atributo de identificação. O leiaute alterna a grafia entre 'id' e 'ID'."""
    return next(
        (str(valor).strip() for nome, valor in elemento.attrib.items() if nome.lower() == "id"), ""
    )


def _exigir_chave(texto: str) -> str:
    if not _CHAVE_RE.fullmatch(texto):
        raise FiscalValidationError(
            "O XML não traz uma chave de acesso da NFS-e Via com 50 posições.",
            field="chave_acesso",
            value=texto,
        )
    return texto


def _conferir_chave(chave: str, avisos: list[str]) -> bool:
    valida = calcular_dv_chave_via(chave[:-1]) == chave[-1]
    if not valida:
        avisos.append("O dígito verificador da chave de acesso não confere (regra 1100).")
    return valida


def _mascarar_cpf(documento: str | None, tipo: str | None) -> str | None:
    """Devolve o CNPJ e oculta o CPF. O que não é CNPJ válido nem CPF sai todo oculto."""
    if documento is None:
        return None
    limpo = re.sub(r"[.\-/\s]", "", documento)
    if re.fullmatch(r"[0-9]{11}", limpo):
        return f"***.{limpo[3:6]}.{limpo[6:9]}-**"
    return limpo if tipo != TIPO_CPF and validate_cnpj_qualquer(limpo) else "***"


def _ocultar_cpf_no_texto(texto: str | None) -> str | None:
    return None if texto is None else _CPF_NO_TEXTO_RE.sub("***", texto)


def _ler_nota(inf: etree._Element, chave: str, avisos: list[str]) -> NotaViaDados:
    cnpj = _texto(inf, "fornec/CNPJ")
    if cnpj is not None and cnpj != chave[CNPJ_NA_CHAVE]:
        avisos.append("O CNPJ do fornecedor difere do CNPJ que consta na chave de acesso.")
    tributos = "valores/trib"
    ibscbs = f"{tributos}/ibscbs"
    return NotaViaDados(
        situacao=_texto(inf, "cStat"),
        data_emissao=_texto(inf, "dhEmi"),
        data_passagem=_texto(inf, "dhCompet"),
        numero=_texto(inf, "nNFSeVia"),
        serie=_texto(inf, "serie"),
        chave_substituida=_texto(inf, "subst/chSubstda"),
        fornecedor_cnpj=cnpj,
        fornecedor_nome=_texto(inf, "fornec/xNome"),
        codigo_trecho=_texto(inf, "serv/cLocOper"),
        nome_trecho=_texto(inf, "serv/xLocOper"),
        nome_praca=_texto(inf, "xPracaEmi"),
        municipio_praca=_texto(inf, "cLocEmi"),
        categoria_veiculo=_texto(inf, "serv/explVia/categVeic"),
        placa=_texto(inf, "serv/explVia/placa"),
        modalidade_pagamento=_texto(inf, "valores/modPagamento"),
        valor_servico=_valor(inf, "valores/vServ", avisos),
        valor_issqn=_valor(inf, f"{tributos}/issqn/vISSQN", avisos),
        cst_ibs_cbs=_texto(inf, f"{ibscbs}/CST"),
        classificacao_tributaria=_texto(inf, f"{ibscbs}/cClassTrib"),
        base_calculo_ibs_cbs=_valor(inf, f"{ibscbs}/vBC", avisos),
        valor_ibs_uf=_valor(inf, f"{ibscbs}/gIBS/uf/vIBSUF", avisos),
        valor_ibs_municipio=_valor(inf, f"{ibscbs}/gIBS/mun/vIBSMun", avisos),
        valor_ibs_total=_valor(inf, f"{ibscbs}/gIBS/vIBSTot", avisos),
        valor_cbs=_valor(inf, f"{ibscbs}/gCBS/vCBS", avisos),
        valor_total_com_ibs_cbs=_valor(inf, f"{ibscbs}/vTotNF", avisos),
    )


def _conferir_motivo(motivo: str | None, justificativa: str | None, avisos: list[str]) -> None:
    if motivo not in MOTIVOS_REJEICAO:
        avisos.append("cMotivo ausente ou fora da tabela oficial (1 a 8 ou 99).")
    if motivo == MOTIVO_OUTROS and justificativa is None:
        avisos.append("cMotivo 99 exige a justificativa em xMotivoRejeita.")
    if motivo != MOTIVO_OUTROS and justificativa is not None:
        avisos.append("xMotivoRejeita só pode ser informado com cMotivo 99 (regra 1186).")


def _ler_manifestacao(inf: etree._Element, chave: str, avisos: list[str]) -> ManifestacaoViaDados:
    codigos = [codigo for codigo in RESULTADOS if _filho(inf, f"e{codigo}") is not None]
    if len(codigos) > 1:
        raise FiscalValidationError(
            "O evento traz aceite e rejeição, que são mutuamente excludentes.",
            field="evento",
            value=codigos,
        )
    if not codigos:
        raise FiscalValidationError(
            "Evento não suportado. São lidos o aceite (203202) e a rejeição (203204).",
            field="evento",
            value=None,
        )
    codigo = codigos[0]
    grupo = _filho(inf, f"e{codigo}")
    sequencia = _texto(inf, "nSeqEvento")
    if sequencia != SEQUENCIA_MANIFESTACAO:
        avisos.append("nSeqEvento deve ser 001 na manifestação (regra 1191).")
    if _identificador(inf) != f"EVT{chave}{codigo}{sequencia or ''}":
        avisos.append("O identificador do evento difere da chave, do código e da sequência.")

    motivo = _texto(grupo, "cMotivo")
    justificativa = _texto(grupo, "xMotivoRejeita")
    if codigo == EVENTO_REJEICAO:
        _conferir_motivo(motivo, justificativa, avisos)
    elif motivo is not None or justificativa is not None:
        avisos.append("O aceite traz campos de rejeição, que não fazem parte do leiaute.")
    return ManifestacaoViaDados(
        codigo_evento=codigo,
        resultado=RESULTADOS[codigo],
        data_evento=_texto(inf, "dhEvento"),
        adquirente_documento=_mascarar_cpf(_texto(grupo, "CNPJCPF"), _texto(grupo, "tpNi")),
        adquirente_nome=_ocultar_cpf_no_texto(_texto(grupo, "xRazaoSocial")),
        codigo_motivo=motivo,
        descricao_motivo=MOTIVOS_REJEICAO.get(motivo or "") if codigo == EVENTO_REJEICAO else None,
        justificativa=_ocultar_cpf_no_texto(justificativa),
    )


def _ler_raiz(xml_content: str | bytes) -> etree._Element:
    """Limita o tamanho e recusa DTD, que não existe em documento fiscal legítimo."""
    tamanho = len(xml_content.encode() if isinstance(xml_content, str) else xml_content)
    if tamanho > TAMANHO_MAXIMO_BYTES:
        raise FiscalValidationError(
            "O XML passa do limite de 1 MB.", field="xml_content", value=tamanho
        )
    if isinstance(xml_content, str):
        # O texto já foi decodificado, então a codificação declarada não vale mais.
        xml_content = _DECLARACAO_XML_RE.sub("", xml_content.lstrip("\ufeff"), count=1).encode()
    raiz = parse_xml(xml_content)
    if raiz.getroottree().docinfo.internalDTD is not None:
        raise FiscalValidationError(
            "O XML traz DTD ou entidades, que não são aceitos.", field="xml_content", value=None
        )
    return raiz


def parse_nfse_via_xml(xml_content: str | bytes) -> NFSeViaResponse:
    """Lê o XML de uma NFS-e Via ou do evento de manifestação do adquirente.

    Raises:
        XMLParseError: XML malformado.
        FiscalValidationError: documento de outro tipo, sem chave, com DTD, acima de 1 MB
            ou evento não suportado.
    """
    raiz = _ler_raiz(xml_content)
    achados = [e for e in raiz.iter() if _nome(e) in ("infNFSeVia", "infEvento")]
    if not achados:
        raise FiscalValidationError(
            "O XML não é de uma NFS-e Via nem de um evento de manifestação.",
            field="xml_content",
            value=_nome(raiz),
        )

    inf = achados[0]
    avisos: list[str] = []
    if len(achados) > 1:
        avisos.append(f"O XML traz {len(achados)} documentos. Só o primeiro foi lido.")
    eh_nota = _nome(inf) == "infNFSeVia"
    if eh_nota:
        chave = _exigir_chave(_identificador(inf).removeprefix("ID").removeprefix("VIA"))
    else:
        chave = _exigir_chave(_texto(inf, "chNFSeVia") or "")
    return NFSeViaResponse(
        tipo_documento="nota" if eh_nota else "manifestacao",
        chave_acesso=chave,
        chave_valida=_conferir_chave(chave, avisos),
        ambiente=_texto(inf, "tpAmb"),
        assinatura_presente=_texto(inf.getparent(), "Signature/SignatureValue") is not None,
        nota=_ler_nota(inf, chave, avisos) if eh_nota else None,
        manifestacao=None if eh_nota else _ler_manifestacao(inf, chave, avisos),
        avisos=avisos,
    )
