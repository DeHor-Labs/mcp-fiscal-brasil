"""Estimativas anuais com receita uniforme e regras de referência de 2026."""

from __future__ import annotations

from bisect import bisect_left
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal
from math import isfinite
from typing import Literal

from .schemas import CustoFatorR, MemoriaSimples, TaxRegimeComparison, TaxRegimeOption

Setor = Literal["comércio", "serviços", "indústria"]
Anexo = Literal["I", "II", "III", "IV", "V"]
AnexoServicos = Literal["fator_r", "III", "IV"]
Resultado = tuple[bool, float | None, float | None, str | None]

_LIMITE_MEI = 81_000
_LIMITE_LUCRO_PRESUMIDO = 78_000_000
_FAIXAS = (180_000, 360_000, 720_000, 1_800_000, 3_600_000, 4_800_000)

# LC 123, anexos I a V. Alíquota nominal em pontos-base e dedução em reais.
_TABELAS = {
    "I": ((400, 0), (730, 5940), (950, 13860), (1070, 22500), (1430, 87300), (1900, 378000)),
    "II": ((450, 0), (780, 5940), (1000, 13860), (1120, 22500), (1470, 85500), (3000, 720000)),
    "III": ((600, 0), (1120, 9360), (1350, 17640), (1600, 35640), (2100, 125640), (3300, 648000)),
    "IV": ((450, 0), (900, 8100), (1020, 12420), (1400, 39780), (2200, 183780), (3300, 828000)),
    "V": ((1550, 0), (1800, 4500), (1950, 9900), (2050, 17100), (2300, 62100), (3050, 540000)),
}
# Repartição do DAS em pontos-base (ISS, PIS + Cofins) por faixa.
_PARTILHA = {
    "III": ((3350, 1560), (3200, 1710), (3250, 1660), (3250, 1660), (3350, 1560), (0, 1950)),
    "IV": ((4450, 2150), (4000, 2500), (4000, 2400), (4000, 2300), (4000, 2200), (0, 2500)),
    "V": ((1400, 1715), (1700, 1715), (1900, 1815), (2100, 1915), (2350, 1715), (0, 2000)),
}
_CENTAVO = Decimal("0.01")


def _reais(valor: Decimal) -> float:
    return float(valor.quantize(_CENTAVO, rounding=ROUND_HALF_UP))


def _memoria_simples(
    faturamento: float,
    setor: Setor,
    folha: float | None,
    anexo_servicos: AnexoServicos,
    exportacao: bool,
) -> MemoriaSimples | None:
    faixa = bisect_left(_FAIXAS, faturamento)
    if faixa == len(_FAIXAS):
        return None
    receita = Decimal(str(faturamento))
    anexo: Anexo
    if setor == "comércio":
        anexo = "I"
    elif setor == "indústria":
        anexo = "II"
    elif anexo_servicos != "fator_r":
        anexo = anexo_servicos
    else:
        anexo = "III" if Decimal(str(folha or 0)) * 100 >= receita * 28 else "V"
    nominal, deducao = _TABELAS[anexo][faixa]
    das = receita * nominal / 10000 - deducao
    reducao = Decimal(0)
    if exportacao:
        iss, pis_cofins = _PARTILHA[anexo][faixa]
        teto = receita * 5 / 100
        if faixa == 4 and anexo in ("III", "IV") and das * iss / 10000 > teto:
            # Na quinta faixa com ISS limitado, a partilha federal muda.
            federal = 2346 if anexo == "III" else 3667
            reducao = teto + (das - teto) * federal / 10000
        else:
            reducao = das * (iss + pis_cofins) / 10000
    bruto = das.quantize(_CENTAVO, rounding=ROUND_HALF_UP)
    liquido = (das - reducao).quantize(_CENTAVO, rounding=ROUND_HALF_UP)
    return MemoriaSimples(
        anexo=anexo,
        faixa=faixa + 1,
        aliquota_nominal_pct=nominal / 100,
        parcela_a_deduzir=deducao,
        reducao_exportacao=float(bruto - liquido),
        das_anual=float(liquido),
    )


def _resultado_simples(faturamento: float, memoria: MemoriaSimples | None) -> Resultado:
    if memoria is None:
        return (
            False,
            None,
            None,
            "Faturamento excede o limite anual do Simples Nacional (R$ 4,8 milhões).",
        )
    return True, round(memoria.das_anual / faturamento * 100, 6), memoria.das_anual, None


def _calc_simples(faturamento: float, setor: Setor, folha: float | None) -> Resultado:
    return _resultado_simples(
        faturamento, _memoria_simples(faturamento, setor, folha, "fator_r", False)
    )


def _custo_fator_r(
    faturamento: float, folha: float, atual: MemoriaSimples, exportacao: bool
) -> CustoFatorR:
    # Cenário opcional de um sócio sem outra remuneração, por 12 meses.
    meta = Decimal(str(faturamento)) * Decimal("0.28")
    bruto = ((meta - Decimal(str(folha))) / 12).quantize(_CENTAVO, rounding=ROUND_CEILING)
    bruto = max(bruto, Decimal(1621))
    inss = (min(bruto, Decimal("8475.55")) * Decimal("0.11")).quantize(
        _CENTAVO, rounding=ROUND_HALF_UP
    )
    base = bruto - max(inss, Decimal("607.20"))
    ir = Decimal(0)
    # O redutor mensal de 2026 zera o IR até R$ 5 mil. Acima, só restam duas faixas neste cenário.
    if bruto > 5000:
        ir = (
            base * Decimal("0.225") - Decimal("675.49")
            if base <= Decimal("4664.68")
            else base * Decimal("0.275") - Decimal("908.73")
        )
        if bruto <= 7350:
            ir -= max(Decimal(0), Decimal("978.62") - bruto * Decimal("0.133145"))
    irrf = _reais(max(ir, Decimal(0)))
    novo = _memoria_simples(faturamento, "serviços", None, "III", exportacao)
    assert novo is not None
    return CustoFatorR(
        pro_labore_mensal=float(bruto),
        inss_mensal=float(inss),
        irrf_mensal=irrf,
        das_anexo_iii_anual=novo.das_anual,
        economia_liquida_anual=round(
            atual.das_anual - novo.das_anual - 12 * (float(inss) + irrf), 2
        ),
    )


def _calc_lucro_presumido(
    faturamento: float, setor: Setor, aliquota_iss: float = 5, exportacao: bool = False
) -> Resultado:
    if faturamento > _LIMITE_LUCRO_PRESUMIDO:
        return (
            False,
            None,
            None,
            "Faturamento excede o limite anual do Lucro Presumido (R$ 78 milhões).",
        )
    # LC 224/2025. Receita uniforme, majoração da CSLL a partir do segundo trimestre.
    excesso = max(0, faturamento - 5_000_000)
    base_irpj = (faturamento + excesso * 0.10) * (0.32 if setor == "serviços" else 0.08)
    base_csll = (faturamento + excesso * 0.10 * 3 / 4) * (0.32 if setor == "serviços" else 0.12)
    irpj = base_irpj * 0.15 + max(0, base_irpj - 240000) * 0.10
    outros = (
        0
        if exportacao
        else faturamento * (0.0365 + (aliquota_iss / 100 if setor == "serviços" else 0.12))
    )
    total = irpj + base_csll * 0.09 + outros
    return True, round(total / faturamento * 100, 6), round(total, 2), None


def _calc_lucro_real_simplificado(
    faturamento: float,
    setor: Setor,
    aliquota_iss: float = 5,
    exportacao: bool = False,
    margem: float = 15,
) -> Resultado:
    lucro = faturamento * (margem / 100)
    outros = (
        0
        if exportacao
        else faturamento * (0.0925 + (aliquota_iss / 100 if setor == "serviços" else 0.12))
    )
    total = lucro * 0.24 + max(0, lucro - 240000) * 0.10 + outros
    return True, round(total / faturamento * 100, 6), round(total, 2), None


def _calc_mei(
    faturamento: float, setor: Literal["comércio", "serviços", "indústria"]
) -> tuple[bool, float | None, float | None, str | None]:
    if faturamento > _LIMITE_MEI:
        return False, None, None, "Faturamento excede o limite anual do MEI (R$ 81 mil)."
    # MEI comum em 2026, uma atividade.
    mensal = 86.05 if setor == "serviços" else 82.05
    total = round(mensal * 12, 2)
    aliquota_efetiva = total / faturamento * 100 if faturamento else 0
    return True, aliquota_efetiva, total, None


def compare_tax_regimes(
    faturamento_anual: float,
    setor: Setor,
    folha_pagamento_anual: float | None = None,
    *,
    exportacao_servicos: bool = False,
    aliquota_iss: float | None = None,
    margem_lucro_real: float = 15,
    anexo_servicos: AnexoServicos = "fator_r",
    estimar_custo_fator_r: bool = False,
) -> TaxRegimeComparison:
    """Compare estimativas anuais, com percentuais de ISS e margem em pontos percentuais.

    exportacao_servicos pressupõe receita integralmente qualificada para as três
    desonerações. O cenário pessoal opcional estima o acréscimo de um novo sócio
    remunerado, sem alterar o ranking de impostos da pessoa jurídica.
    """
    if not isfinite(faturamento_anual) or faturamento_anual < 0.01:
        raise ValueError("Informe faturamento_anual finito de pelo menos R$ 0,01")
    if setor not in ("comércio", "indústria", "serviços"):
        raise ValueError("Setor inválido")
    if folha_pagamento_anual is not None and (
        not isfinite(folha_pagamento_anual) or folha_pagamento_anual < 0
    ):
        raise ValueError("Informe folha anual finita e não negativa")
    if not 0 <= margem_lucro_real <= 100:
        raise ValueError("margem_lucro_real deve ficar entre 0 e 100%")
    if anexo_servicos not in ("fator_r", "III", "IV"):
        raise ValueError("Informe fator_r, III ou IV")
    if setor != "serviços" and (
        exportacao_servicos
        or aliquota_iss is not None
        or anexo_servicos != "fator_r"
        or estimar_custo_fator_r
    ):
        raise ValueError(
            "Exportação de serviços, ISS, anexo de serviços e Fator R exigem setor serviços"
        )
    if aliquota_iss is not None and not 0 <= aliquota_iss <= 5:
        raise ValueError("Informe ISS em percentual entre 0 e 5")
    if exportacao_servicos and aliquota_iss:
        raise ValueError("A exportação integral qualificada pressupõe ISS zero")
    iss = 0 if exportacao_servicos else (5 if aliquota_iss is None else aliquota_iss)
    memoria = _memoria_simples(
        faturamento_anual, setor, folha_pagamento_anual, anexo_servicos, exportacao_servicos
    )
    pessoal = None
    if estimar_custo_fator_r:
        if memoria is None or memoria.anexo != "V":
            raise ValueError(
                "O cenário de aumento da folha exige atividade sujeita ao Fator R abaixo de 28% e dentro do Simples"
            )
        pessoal = _custo_fator_r(
            faturamento_anual, folha_pagamento_anual or 0, memoria, exportacao_servicos
        )
    opcoes_calc = [
        ("mei", _calc_mei(faturamento_anual, setor)),
        ("simples_nacional", _resultado_simples(faturamento_anual, memoria)),
        (
            "lucro_presumido",
            _calc_lucro_presumido(faturamento_anual, setor, iss, exportacao_servicos),
        ),
        (
            "lucro_real",
            _calc_lucro_real_simplificado(
                faturamento_anual, setor, iss, exportacao_servicos, margem_lucro_real
            ),
        ),
    ]

    opcoes: list[TaxRegimeOption] = []
    for regime, (aplicavel, alíquota, imposto, motivo) in opcoes_calc:
        pros: list[str] = []
        contras: list[str] = []
        if regime == "mei":
            pros = ["Tributacao fixa mensal", "Burocracia minima"]
            contras = ["Limite baixo de faturamento", "Restrito a algumas atividades"]
        elif regime == "simples_nacional":
            pros = ["Recolhimento unificado (DAS)", "Aliquotas progressivas"]
            contras = ["Limite de R$ 4,8 mi anual", "Limitacoes em serviços especificos"]
        elif regime == "lucro_presumido":
            pros = ["Calculo simples", "Aproveitamento de margens altas"]
            contras = ["PIS/COFINS cumulativos", "Pode pagar imposto sobre lucro inexistente"]
        else:
            pros = [
                "Sem teto de faturamento",
                "PIS/COFINS não-cumulativos com creditos",
                "Imposto sobre lucro real",
            ]
            contras = [
                "Burocracia alta (escrituracao completa)",
                "Custo contabil maior",
                "Antecipacoes mensais",
            ]
        opcoes.append(
            TaxRegimeOption(
                regime=regime,
                aplicavel=aplicavel,
                motivo_inaplicavel=motivo,
                aliquota_efetiva_estimada=alíquota,
                imposto_anual_estimado=imposto,
                pros=pros,
                contras=contras,
            )
        )

    aplicaveis = [o for o in opcoes if o.aplicavel and o.imposto_anual_estimado is not None]
    if not aplicaveis:
        raise RuntimeError("Nenhum regime aplicavel ao cenário fornecido")

    aplicaveis.sort(key=lambda o: o.imposto_anual_estimado or 0)
    melhor = aplicaveis[0]
    pior_aplicavel = aplicaveis[-1]
    economia = (pior_aplicavel.imposto_anual_estimado or 0) - (melhor.imposto_anual_estimado or 0)

    fontes = [
        "https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp123.htm",
        "https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp224.htm",
        "https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp116.htm",
    ]
    notas = [
        "Estimativa de 2026 com receita uniforme e RBT12 constante. LC 123, art. 18 e anexos I a V. A elegibilidade considera apenas faturamento. Valide atividade e demais requisitos com contador.",
        f"Margem tributável do Lucro Real de {margem_lucro_real:g}%, sem créditos. Não inclui custos de folha, incentivos nem regimes especiais.",
        f"ISS de {iss:g}% no Presumido e no Real."
        if setor == "serviços"
        else "ICMS estimado em 12% no Presumido e no Real.",
    ]
    incompleto = False
    if setor == "serviços" and anexo_servicos == "fator_r":
        notas.append(
            "Atividade sujeita ao Fator R. Folha omitida equivale a zero. O Anexo III exige pelo menos 28% da receita."
        )
    if melhor.regime == "mei":
        notas.append("Confirme se a atividade é permitida ao MEI antes de comparar.")
        incompleto = True
    if memoria and memoria.faixa == 6 and not exportacao_servicos:
        notas.append(
            "Acima do sublimite de R$ 3,6 milhões, avalie ICMS ou ISS fora do DAS e o momento do impedimento. A simulação exibe apenas o DAS da sexta faixa."
        )
        fontes.append(
            "https://www8.receita.fazenda.gov.br/SIMPLESNACIONAL/noticias/noticiacompleta.aspx?id=0603496D-44CE-4997-B59F-D4693AC35165"
        )
        incompleto = True
    if memoria and memoria.anexo == "IV":
        notas.append("A CPP do Anexo IV é devida fora do DAS e não foi estimada.")
        incompleto = True
    if exportacao_servicos:
        notas.append(
            "Receita integral de serviços com tomador e resultado no exterior e ingresso de divisas. Exclui ISS, PIS e Cofins. Pagamento estrangeiro por si só não basta. Confirme LC 116, art. 2º e MP 2.158-35, art. 14."
        )
        fontes.extend(
            [
                "https://www.planalto.gov.br/ccivil_03/mpv/2158-35.htm",
                "https://www.planalto.gov.br/ccivil_03/leis/2002/l10637.htm",
                "https://www.planalto.gov.br/ccivil_03/leis/2003/l10.833.htm",
            ]
        )
    if pessoal:
        notas.append(
            "Cenário alternativo fora do ranking da empresa. Novo pró-labore uniforme por 12 meses, mínimo de R$ 1.621, sem outra renda ou dependentes. INSS de 11% até o teto e IRRF mensal, sem ajuste anual. A economia líquida compara DAS V e III após retenções pessoais."
        )
        fontes.extend(
            [
                "https://www.gov.br/receitafederal/pt-br/assuntos/meu-imposto-de-renda/tabelas/2026",
                "https://portalin.inss.gov.br/portaria990",
                "https://www.gov.br/inss/pt-br/direitos-e-deveres/inscricao-e-contribuicao/tabela-de-contribuicao-mensal",
            ]
        )
    return TaxRegimeComparison(
        cenario_faturamento_anual=faturamento_anual,
        cenario_setor=setor,
        folha_pagamento_anual=folha_pagamento_anual,
        opcoes=[*aplicaveis, *(o for o in opcoes if not o.aplicavel)],
        melhor_opcao="indeterminado" if incompleto else melhor.regime,
        economia_anual_vs_pior=None if incompleto else round(economia, 2),
        simples=memoria,
        fator_r=pessoal,
        observacoes=" ".join(notas),
        fontes=fontes,
    )
