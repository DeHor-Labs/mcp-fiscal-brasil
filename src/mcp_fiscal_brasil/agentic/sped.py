"""Sumarizacao executiva de arquivos SPED."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Literal

from mcp_fiscal_brasil._core import get_logger

from ..shared.validators import validar_caminho_arquivo
from ..sped.tools import (
    CAMPO_0110_REGIME,
    CAMPO_E110_RECOLHER,
    CAMPO_E110_TOT_DEBITOS,
    CAMPO_VALOR,
    REGIME_0110,
    _parse_abertura,
    _parse_linha_sped,
    analisar_sped,
    valor_monetario,
)
from .schemas import SPEDSummary

logger = get_logger(__name__)


_TIPO_MAP: dict[str, Literal["fiscal", "contribuicoes", "ecf", "ecd", "desconhecido"]] = {
    "EFD-ICMS-IPI": "fiscal",
    "EFD-Contribuicoes": "contribuicoes",
    "ECD": "ecd",
    "ECF": "ecf",
}

# Mapeamento de registro -> chave de métrica no SPEDSummary.metricas_chave.
# Usado apenas para M210 e M610 (VL_CONT_PER, contribuição do período).
# O registro E110 é processado separadamente porque expõe dois campos distintos.
_METRICA_REGISTRO: dict[str, str] = {
    "M210": "pis_total",
    "M610": "cofins_total",
}


def _extrair_metricas_financeiras(
    conteudo: str, avisos: list[str] | None = None
) -> dict[str, float]:
    """Extrai e soma valores monetários de registros fiscais relevantes.

    Varre as linhas do arquivo SPED uma única vez, acumulando os valores
    dos registros M210, M610 e E110 nas métricas correspondentes.
    Também captura o regime PIS/COFINS do registro 0110.

    Semântica dos valores retornados (importante para comparações):
      - pis_total e cofins_total são contribuições do período antes do desconto
        de créditos. Não equivalem necessariamente ao saldo a recolher.
      - icms_total_debitos é o total BRUTO de débitos por saídas/prestações,
        ANTES de subtrair créditos e deduções. Serve como informativo sobre o
        volume de operações tributadas, mas NÃO deve ser somado aos demais para
        calcular carga fiscal total.

    Guias práticos da EFD Contribuições 1.35 e EFD ICMS/IPI 3.2.2:
      M210 e M610 campo 16 (13 até 2018) = VL_CONT_PER
      E110 campo 2 (índice 0) = VL_TOT_DEBITOS   - débitos BRUTOS de ICMS
      E110 campo 13 (índice 11) = VL_ICMS_RECOLHER - ICMS a recolher (líquido)

    Args:
        conteudo: Texto completo do arquivo SPED (separado por pipes).

    Returns:
        Dicionário com as métricas extraídas:
          - pis_total: soma de VL_CONT_PER de todos os M210
          - cofins_total: soma de VL_CONT_PER de todos os M610
          - icms_total_debitos: soma de VL_TOT_DEBITOS do E110 (débitos BRUTOS, informativo)
          - icms_a_recolher: soma de VL_ICMS_RECOLHER do E110 (valor líquido a recolher)
          - regime_pis_cofins: 0.0=nao detectado, 1.0=não cumulativo, 2.0=cumulativo, 3.0=ambos
    """
    acumuladores: dict[str, float] = {
        "pis_total": 0.0,
        "cofins_total": 0.0,
        "icms_total_debitos": 0.0,
        "icms_a_recolher": 0.0,
        "regime_pis_cofins": 0.0,
    }

    def acumular(metrica: str, indice: int, campos: list[str], numero: int) -> None:
        valor = valor_monetario(campos[indice + 1]) if len(campos) > indice + 1 else None
        if valor is None or not math.isfinite(acumuladores[metrica] + valor):
            if avisos is not None:
                avisos.append(
                    f"{campos[0]} na linha {numero}, campo {indice + 2} ausente ou inválido. "
                    f"Total parcial em {metrica}."
                )
            return
        acumuladores[metrica] += valor

    tamanho = 16
    for numero, linha in enumerate(conteudo.splitlines(), 1):
        linha = linha.strip()
        if not linha:
            continue
        campos = _parse_linha_sped(linha)
        if not campos:
            continue

        registro = campos[0]
        campos_dados = campos[1:]  # sem o campo REG

        if registro == "0000":
            # Uma linha moderna truncada pode ter exatamente 13 campos.
            tipo, abertura = _parse_abertura(campos)
            antigo = (
                tipo == "EFD-Contribuicoes"
                and abertura is not None
                and abertura.periodo_inicial is not None
                and abertura.periodo_inicial.year < 2019
            )
            tamanho = 13 if antigo else 16
        elif registro in CAMPO_VALOR:
            if len(campos) != tamanho:
                if avisos is not None:
                    avisos.append(
                        f"{registro} na linha {numero} ignorado por leiaute inválido. Total parcial."
                    )
                continue
            idx = 11 if tamanho == 13 else CAMPO_VALOR[registro]
            acumular(_METRICA_REGISTRO[registro], idx, campos, numero)

        elif registro == "E110":
            acumular("icms_total_debitos", CAMPO_E110_TOT_DEBITOS, campos, numero)
            acumular("icms_a_recolher", CAMPO_E110_RECOLHER, campos, numero)

        elif registro == "0110" and CAMPO_0110_REGIME < len(campos_dados):
            cod = campos_dados[CAMPO_0110_REGIME].strip()
            if cod in REGIME_0110:
                anterior = acumuladores["regime_pis_cofins"]
                novo = float(cod)
                if anterior != 0.0 and anterior != novo:
                    logger.warning(
                        "divergencia_regime_pis_cofins",
                        regime_anterior=anterior,
                        regime_novo=novo,
                        mensagem=(
                            "Arquivo contém múltiplos registros 0110 com regimes distintos. "
                            "Será mantido o último encontrado. Comparações entre períodos "
                            "podem ser inválidas."
                        ),
                    )
                acumuladores["regime_pis_cofins"] = novo

    return acumuladores


async def summarize_sped(file_path: str | Path) -> SPEDSummary:
    """
    Sumarizacao executiva de um arquivo SPED.

    Le o arquivo, identifica tipo (Fiscal, Contribuicoes, ECF, ECD), extrai
    período, empresa, total de registros e produz resumo em pt-BR.

    Para EFD-Contribuicoes extrai pis_total (M210 VL_CONT_PER) e
    cofins_total (M610 VL_CONT_PER) - ambos antes do desconto de créditos.
    Para EFD ICMS/IPI extrai dois campos do E110:
      - icms_a_recolher (VL_ICMS_RECOLHER, campo 13): valor líquido a recolher.
      - icms_total_debitos (VL_TOT_DEBITOS, campo 02): total BRUTO de débitos
        por saídas/prestações, informativo, NÃO comparável com os demais.
    O regime PIS/COFINS (0110 COD_INC_TRIB) é capturado como regime_pis_cofins
    (1.0=não cumulativo, 2.0=cumulativo, 3.0=ambos).

    Args:
        file_path: Caminho para arquivo .txt do SPED.

    Returns:
        SPEDSummary com período, empresa, metricas e resumo executivo.

    Exemplo:
        sumário = await summarize_sped("/tmp/sped_fiscal_201912.txt")
        print(sumário.resumo)
        for metrica, valor in sumário.metricas_chave.items():
            print(f"{metrica}: {valor}")
    """
    path = validar_caminho_arquivo(file_path, label="Arquivo SPED")
    conteudo = path.read_text(encoding="latin-1")
    analise = await analisar_sped(conteudo, nome_arquivo=path.name)
    if analise.resumo and analise.resumo.tipos_registros.get("0000", 0) > 1:
        raise ValueError("Mais de um registro 0000. Envie uma escrituração por arquivo.")
    metricas_financeiras = _extrair_metricas_financeiras(conteudo, analise.avisos)

    tipo_norm = _TIPO_MAP.get(analise.tipo_sped, "desconhecido")

    cnpj = None
    razao = None
    periodo_ini = None
    periodo_fim = None
    total_registros = 0
    tipos_registros: dict[str, int] = {}

    if analise.abertura:
        cnpj = analise.abertura.cnpj
        razao = analise.abertura.nome_empresarial

    if analise.resumo:
        periodo_ini = analise.resumo.periodo_inicial
        periodo_fim = analise.resumo.periodo_final
        total_registros = analise.resumo.total_registros
        tipos_registros = analise.resumo.tipos_registros
        if not cnpj:
            cnpj = analise.resumo.cnpj
        if not razao:
            razao = analise.resumo.razao_social

    total_blocos = len({k[0] for k in tipos_registros if k})

    metricas: dict[str, float] = {
        "total_registros": float(total_registros),
        "tipos_distintos": float(len(tipos_registros)),
        **metricas_financeiras,
    }

    inconsistencias = list(analise.erros) + [f"AVISO: {a}" for a in analise.avisos]

    periodo_str = ""
    if periodo_ini and periodo_fim:
        periodo_str = f" entre {periodo_ini.isoformat()} e {periodo_fim.isoformat()}"
    elif periodo_ini:
        periodo_str = f" iniciado em {periodo_ini.isoformat()}"

    empresa_str = f" para {razao}" if razao else ""
    regime_str = ""
    cod_regime = int(metricas_financeiras.get("regime_pis_cofins", 0.0))
    if str(cod_regime) in REGIME_0110:
        nome_regime = REGIME_0110.get(str(cod_regime), "")
        regime_str = f" Regime PIS/COFINS: {nome_regime}."

    resumo = (
        f"Arquivo SPED {analise.tipo_sped}{empresa_str}{periodo_str}: "
        f"{total_registros} registros válidos em {total_blocos} blocos."
        f"{regime_str} "
        f"{len(inconsistencias)} inconsistencia(s) identificada(s)."
    )

    return SPEDSummary(
        arquivo=path.name,
        tipo=tipo_norm,
        periodo_inicio=periodo_ini,
        periodo_fim=periodo_fim,
        total_registros=total_registros,
        total_blocos=total_blocos,
        cnpj=cnpj,
        razao_social=razao,
        inconsistencias=inconsistencias,
        versao_metricas=2,
        metricas_chave=metricas,
        resumo=resumo,
    )
