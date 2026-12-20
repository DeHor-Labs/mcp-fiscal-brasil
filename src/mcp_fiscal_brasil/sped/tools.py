"""Ferramentas MCP para analise de arquivos SPED."""

import math
import re
from datetime import date

from .._core import get_logger
from .schemas import InfoAberturaSPED, ResumoPeriodoSPED, SPEDAnaliseResponse

logger = get_logger(__name__)

# Posições dos campos com valores monetários por registro (layout pipe-delimitado).
# Os índices referem-se à lista campos[1:] retornada por listar_registros_sped
# (ou seja, após remover o campo REG que ocupa a posição 0 da linha completa).
#
# Fontes:
#   Guia Prático EFD Contribuições 1.35, registros 0000, 0110, M210 e M610.
#   VL_CONT_PER ocupa o campo 13 até 2018 e o campo 16 desde 2019.
#   EFD ICMS/IPI: Guia Prático EFD ICMS/IPI, Ato COTEPE/ICMS 44/2018 (versao 018)
#     E110 layout completo (campos 01 a 15):
#       campo 02 (índice  0) = VL_TOT_DEBITOS       - total de débitos BRUTOS de saídas/prestações
#       campo 03 (índice  1) = VL_AJ_DEBITOS        - ajustes a débito por doc. fiscal
#       campo 04 (índice  2) = VL_TOT_AJ_DEBITOS    - total de ajustes a débito
#       campo 05 (índice  3) = VL_ESTORNOS_CRED     - estornos de créditos
#       campo 06 (índice  4) = VL_TOT_CREDITOS      - total de créditos por entradas
#       campo 07 (índice  5) = VL_AJ_CREDITOS       - ajustes a crédito por doc. fiscal
#       campo 08 (índice  6) = VL_TOT_AJ_CREDITOS   - total de ajustes a crédito
#       campo 09 (índice  7) = VL_ESTORNOS_DEB      - estornos de débitos
#       campo 10 (índice  8) = VL_SLD_CREDOR_ANT    - saldo credor do período anterior
#       campo 11 (índice  9) = VL_SLD_APURADO       - saldo devedor apurado (= débitos - créditos)
#       campo 12 (índice 10) = VL_TOT_DED           - total de deduções
#       campo 13 (índice 11) = VL_ICMS_RECOLHER     - ICMS a recolher (= VL_SLD_APURADO - VL_TOT_DED)
#       campo 14 (índice 12) = VL_SLD_CREDOR_TRANSPORTAR
#       campo 15 (índice 13) = DEB_ESP              - valores extra-apuração
# Constantes de layout expostas como nomes públicos para que módulos consumidores
# (ex.: agentic/sped.py) possam importá-las sem acoplamento a nomes privados (_).
# O typechecker verifica esses imports normalmente pois os nomes são públicos.

CAMPO_VALOR: dict[str, int] = {
    "M210": 14,
    "M610": 14,
}

# Para o registro E110 são extraídos dois campos com semânticas distintas.
# Usar CAMPO_E110_* em vez de CAMPO_VALOR para o processamento especializado do ICMS.
CAMPO_E110_TOT_DEBITOS: int = 0  # campo 02 - VL_TOT_DEBITOS: débitos BRUTOS (informativo)
CAMPO_E110_RECOLHER: int = 11  # campo 13 - VL_ICMS_RECOLHER: valor LÍQUIDO a recolher

# Campo do regime PIS/COFINS no registro 0110
CAMPO_0110_REGIME: int = 0  # COD_INC_TRIB
REGIME_0110: dict[str, str] = {
    "1": "não cumulativo",
    "2": "cumulativo",
    "3": "não cumulativo e cumulativo",
}

# Aliases com underscore mantidos para compatibilidade com código legado.
# Novos módulos devem importar os nomes sem underscore acima.
_CAMPO_VALOR = CAMPO_VALOR
_CAMPO_E110_TOT_DEBITOS = CAMPO_E110_TOT_DEBITOS
_CAMPO_E110_RECOLHER = CAMPO_E110_RECOLHER
_CAMPO_0110_REGIME = CAMPO_0110_REGIME
_REGIME_0110 = REGIME_0110


def valor_monetario(valor: str | None) -> float | None:
    """Distingue zero de valor ausente ou inválido nos campos de moeda da EFD."""
    texto = (valor or "").strip()
    if not re.fullmatch(r"-?(?:[0-9]+|[0-9]{1,3}(?:\.[0-9]{3})+)(?:,[0-9]{1,2})?", texto):
        return None
    numero = float(texto.replace(".", "").replace(",", "."))
    return numero if math.isfinite(numero) else None


def _to_float(valor: str | None) -> float:
    """Adaptador legado. Para somar tributos, use valor_monetario e trate dados ausentes."""
    try:
        numero = float((valor or "").strip().replace(".", "").replace(",", "."))
    except ValueError:
        return 0.0
    return numero if math.isfinite(numero) else 0.0


def _parse_linha_sped(linha: str) -> list[str]:
    """Analisa uma linha SPED (delimitada por '|') e remove os pipes externos."""
    if linha.startswith("|"):
        linha = linha[1:]
    if linha.endswith("|"):
        linha = linha[:-1]
    return linha.split("|")


def _to_date(valor: str) -> date | None:
    """Converte data SPED (DDMMAAAA) em objeto date."""
    valor = valor.strip()
    if len(valor) == 8 and valor.isdigit():
        try:
            return date(int(valor[4:]), int(valor[2:4]), int(valor[:2]))
        except ValueError:
            return None
    return None


def _parse_abertura(campos: list[str]) -> tuple[str, InfoAberturaSPED | None]:
    """O campo 03 indica finalidade, não tipo. Cada EFD tem seu próprio 0000."""

    def get(i: int) -> str | None:
        return campos[i].strip() or None

    if len(campos) > 1 and campos[1] in {"LECD", "LECF"}:
        return campos[1][1:], None

    # Guia Prático EFD Contribuições 1.35 e Guia Prático EFD ICMS/IPI 3.2.2.
    # Verificar também o par de datas evita tratar uma EFD truncada como outra.
    if len(campos) == 14 and _to_date(campos[5]) and _to_date(campos[6]):
        return "EFD-Contribuicoes", InfoAberturaSPED(
            codigo_versao_leiaute=get(1),
            tipo_escrituracao=get(2),
            indicador_situacao=get(3),
            num_rec_anterior=get(4),
            periodo_inicial=_to_date(campos[5]),
            periodo_final=_to_date(campos[6]),
            nome_empresarial=get(7),
            cnpj=get(8),
            uf=get(9),
            cod_municipio=get(10),
            suframa=get(11),
            ind_nat_pj=get(12),
            ind_ativ=get(13),
        )
    if len(campos) == 15 and _to_date(campos[3]) and _to_date(campos[4]):
        return "EFD-ICMS-IPI", InfoAberturaSPED(
            codigo_versao_leiaute=get(1),
            tipo_escrituracao=get(2),
            periodo_inicial=_to_date(campos[3]),
            periodo_final=_to_date(campos[4]),
            nome_empresarial=get(5),
            cnpj=get(6),
            cpf=get(7),
            uf=get(8),
            ie=get(9),
            cod_municipio=get(10),
            im=get(11),
            suframa=get(12),
            ind_perfil=get(13),
            ind_ativ=get(14),
        )
    return "Desconhecido", None


async def analisar_sped(conteudo: str, nome_arquivo: str | None = None) -> SPEDAnaliseResponse:
    """
    Analisa um arquivo SPED e extrai informações sobre o período, empresa e tipos de registros.

    Suporta EFD-ICMS/IPI, EFD-Contribuições, ECD e ECF.

    Args:
        conteudo: Conteúdo do arquivo SPED como string (formato pipe-delimitado)
        nome_arquivo: Nome do arquivo (opcional, para informação)

    Returns:
        SPEDAnaliseResponse com resumo do arquivo, informações da empresa e contagem de registros.
    """
    logger.info("sped_analysis_started", nome_arquivo=nome_arquivo or "desconhecido")

    abertura: InfoAberturaSPED | None = None
    tipos_registros: dict[str, int] = {}
    erros: list[str] = []
    avisos: list[str] = []
    tipo_sped = "Desconhecido"

    linhas = [linha for linha in conteudo.strip().splitlines() if linha.strip()]
    total = len(linhas)

    for _num_linha, linha in enumerate(linhas, 1):
        linha = linha.strip()
        campos = _parse_linha_sped(linha)
        if not campos:
            continue

        registro = campos[0]
        tipos_registros[registro] = tipos_registros.get(registro, 0) + 1

        # Registro de abertura
        if registro == "0000" and tipos_registros[registro] == 1:
            tipo_sped, abertura = _parse_abertura(campos)
            if tipo_sped == "Desconhecido":
                avisos.append("Registro 0000 com leiaute não reconhecido ou datas inválidas.")

    # Verifica presença de registros obrigatórios
    if "0000" not in tipos_registros:
        erros.append("Registro 0000 (abertura) não encontrado - arquivo possivelmente inválido")
    if tipos_registros.get("0000", 0) > 1:
        avisos.append(
            "Mais de um registro 0000. A identificação corresponde à primeira abertura. Separe as escriturações."
        )
    if "9999" not in tipos_registros:
        avisos.append("Registro 9999 (encerramento) não encontrado - arquivo pode estar incompleto")

    resumo = ResumoPeriodoSPED(
        periodo_inicial=abertura.periodo_inicial if abertura else None,
        periodo_final=abertura.periodo_final if abertura else None,
        total_registros=total,
        tipos_registros=tipos_registros,
        cnpj=abertura.cnpj if abertura else None,
        razao_social=abertura.nome_empresarial if abertura else None,
        uf=abertura.uf if abertura else None,
    )

    return SPEDAnaliseResponse(
        tipo_sped=tipo_sped,
        abertura=abertura,
        resumo=resumo,
        avisos=avisos,
        erros=erros,
    )


async def listar_registros_sped(
    conteudo: str, tipo_registro: str
) -> list[dict[str, str | list[str]]]:
    """
    Lista todos os registros de um determinado tipo em um arquivo SPED.

    Args:
        conteudo: Conteúdo do arquivo SPED
        tipo_registro: Código do registro a buscar (ex: 'C100', 'E110', '0140')

    Returns:
        Lista de dicionários com os campos de cada ocorrência do registro.
        Cada dicionário contém:
        - "registro": código do registro (string)
        - "campos": lista de campos (excluindo REG), indexável por posição
        - "raw": linha original intacta (string)
    """
    tipo_registro = tipo_registro.upper().strip()
    resultado: list[dict[str, str | list[str]]] = []

    for linha in conteudo.strip().splitlines():
        linha = linha.strip()
        if not linha:
            continue
        campos = _parse_linha_sped(linha)
        if campos and campos[0] == tipo_registro:
            resultado.append(
                {
                    "registro": tipo_registro,
                    "campos": campos[1:],  # lista indexável, sem o campo REG
                    "raw": linha,
                }
            )

    return resultado
