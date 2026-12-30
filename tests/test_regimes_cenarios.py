"""Casos de regressão dos relatos #146 e #200."""

import json
from typing import Literal

import pytest
from fastapi.testclient import TestClient
from fastmcp import Client
from typer.testing import CliRunner

from mcp_fiscal_brasil.agentic import compare_tax_regimes
from mcp_fiscal_brasil.api import app as api
from mcp_fiscal_brasil.cli import app as cli
from mcp_fiscal_brasil.server import app


@pytest.mark.parametrize(
    ("receita", "setor", "folha", "anexo", "aliquota", "das"),
    [
        (4_500_000, "comércio", 0, "I", 10.6, 477000),
        (4_500_000, "indústria", 0, "II", 14, 630000),
        (4_500_000, "serviços", 1_260_000, "III", 18.6, 837000),
        (4_500_000, "serviços", 0, "V", 18.5, 832500),
        (600_000, "serviços", 200000, "III", 10.56, 63360),
        (450_000, "serviços", 125999.99, "V", 17.3, 77850),
        (450_000, "serviços", 126000, "III", 9.58, 43110),
    ],
)
def test_das(receita: int, setor: str, folha: float, anexo: str, aliquota: float, das: int) -> None:
    r = compare_tax_regimes(receita, setor, folha)
    s = next(o for o in r.opcoes if o.regime == "simples_nacional")
    assert s.imposto_anual_estimado == das
    assert s.aliquota_efetiva_estimada == aliquota
    assert r.simples.anexo == anexo
    if receita > 3600000:
        assert "sublimite" in r.observacoes
        assert r.melhor_opcao == "indeterminado"


@pytest.mark.parametrize("folha", [0, 1_260_000])
def test_anexo_iv_independe_da_folha(folha: int) -> None:
    r = compare_tax_regimes(4500000, "serviços", folha, anexo_servicos="IV")
    assert r.simples.anexo == "IV"
    assert r.simples.das_anual == 657000
    assert "CPP" in r.observacoes


def test_exportacao_integral_e_margem() -> None:
    r = compare_tax_regimes(450000, "serviços", exportacao_servicos=True, margem_lucro_real=60)
    op = {o.regime: o.imposto_anual_estimado for o in r.opcoes}
    assert op["simples_nacional"] == 48928.73  # 77850 x (1 - 19% - 18,15%)
    assert op["lucro_presumido"] == 34560
    assert op["lucro_real"] == 67800
    assert r.simples is not None
    assert r.simples.reducao_exportacao == 28921.27


def test_fator_r_separa_custo_pessoal_do_das() -> None:
    r = compare_tax_regimes(450000, "serviços", estimar_custo_fator_r=True)
    assert r.simples.das_anual == 77850
    assert r.fator_r.pro_labore_mensal == 10500
    assert r.fator_r.inss_mensal == 932.31
    assert r.fator_r.irrf_mensal == 1722.38
    assert r.fator_r.das_anexo_iii_anual == 43110
    assert r.fator_r.economia_liquida_anual == 2883.72


@pytest.mark.parametrize("iss", [0, 2, 5])
def test_iss(iss: int) -> None:
    r = compare_tax_regimes(450000, "serviços", aliquota_iss=iss)
    op = {o.regime: o.imposto_anual_estimado for o in r.opcoes}
    assert op["lucro_presumido"] == 50985 + 4500 * iss
    assert op["lucro_real"] == 57825 + 4500 * iss


@pytest.mark.parametrize(
    "params",
    [
        {"aliquota_iss": 6},
        {"margem_lucro_real": -1},
        {"folha_pagamento_anual": -1},
        {"faturamento_anual": float("inf")},
        {"anexo_servicos": "IV", "estimar_custo_fator_r": True},
    ],
)
def test_argumentos_invalidos(params: dict[str, float | str | bool]) -> None:
    with pytest.raises(ValueError):
        compare_tax_regimes(**({"setor": "serviços", "faturamento_anual": 500000} | params))


def test_cli_e_api() -> None:
    args = [
        "regimes",
        "--faturamento",
        "450000",
        "--setor",
        "serviços",
        "--exportacao-servicos",
        "--margem-lucro-real",
        "60",
        "--json",
    ]
    result = CliRunner().invoke(cli, args)
    assert result.exit_code == 0, result.stdout
    client = TestClient(api)
    params = {
        "faturamento_anual": 450000,
        "setor": "serviços",
        "exportacao_servicos": True,
        "margem_lucro_real": 60,
    }
    assert client.get("/v1/agentic/regimes", params=params).json() == json.loads(result.stdout)
    assert (
        client.get("/v1/agentic/regimes", params=params | {"setor": "comércio"}).status_code == 422
    )


@pytest.mark.asyncio
async def test_regimes_mcp() -> None:
    args = {
        "faturamento_anual": 450000,
        "setor": "serviços",
        "exportacao_servicos": True,
        "estimar_custo_fator_r": True,
    }
    async with Client(app) as client:
        result = await client.call_tool("compare_tax_regimes", args)
    assert result.structured_content["simples"]["das_anual"] == 48928.73
    assert result.structured_content["fator_r"]["economia_liquida_anual"] < 0


@pytest.mark.parametrize(("anexo", "federal"), [("III", 2346), ("IV", 3667)])
def test_exportacao_com_iss_limitado(anexo: Literal["III", "IV"], federal: int) -> None:
    r = compare_tax_regimes(3_600_000, "serviços", exportacao_servicos=True, anexo_servicos=anexo)
    das = 630_360 if anexo == "III" else 608_220
    assert r.simples is not None
    assert r.simples.das_anual == round((das - 180_000) * (1 - federal / 10000), 2)


def test_majora_presuncao_apenas_no_excedente() -> None:
    r = compare_tax_regimes(6000000, "serviços", exportacao_servicos=True)
    presumido = next(o for o in r.opcoes if o.regime == "lucro_presumido")
    assert presumido.imposto_anual_estimado == 638960


def test_margem_zero_na_exportacao() -> None:
    r = compare_tax_regimes(450000, "serviços", exportacao_servicos=True, margem_lucro_real=0)
    assert r.melhor_opcao == "lucro_real"
    assert r.opcoes[0].imposto_anual_estimado == 0


@pytest.mark.parametrize("exportacao,desconto,liquido", [(False, 0, 0.17), (True, 0.09, 0.08)])
def test_reducao_concilia_em_centavos(exportacao: bool, desconto: float, liquido: float) -> None:
    r = compare_tax_regimes(2.75, "serviços", anexo_servicos="III", exportacao_servicos=exportacao)
    assert r.simples is not None
    assert r.simples.reducao_exportacao == desconto
    assert r.simples.das_anual == liquido


@pytest.mark.parametrize("anexo", ["III", "IV"])
def test_exportacao_sexta_faixa_sem_iss_externo(anexo: Literal["III", "IV"]) -> None:
    r = compare_tax_regimes(4_500_000, "serviços", anexo_servicos=anexo, exportacao_servicos=True)
    assert "sublimite" not in r.observacoes
    assert (r.melhor_opcao == "indeterminado") == (anexo == "IV")
    assert (r.economia_anual_vs_pior is None) == (anexo == "IV")


def test_cli_json_indeterminado_exige_aceite() -> None:
    args = ["regimes", "--faturamento", "60000", "--setor", "comércio", "--json"]
    runner = CliRunner()
    legado = runner.invoke(cli, args)
    assert legado.exit_code == 1
    assert json.loads(legado.stdout)["ok"] is False
    atual = runner.invoke(cli, [*args, "--aceitar-indeterminado"])
    assert atual.exit_code == 0
    assert json.loads(atual.stdout)["melhor_opcao"] == "indeterminado"
