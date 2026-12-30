"""Tests for SPED parsing edge cases."""

from mcp_fiscal_brasil.sped.tools import analisar_sped, listar_registros_sped


async def test_analisar_sped_ignores_blank_lines_in_total_records() -> None:
    content = (
        "|0000|018|0|01012024|31012024|EMPRESA TESTE LTDA|12345678000195||SP|123456789|3550308|||A|0|\n"
        "\n"
        "|9999|2|\n"
    )

    response = await analisar_sped(content)

    assert response.resumo is not None
    assert response.resumo.total_registros == 2
    assert response.resumo.tipos_registros == {"0000": 1, "9999": 1}
    assert response.erros == []


async def test_analisar_sped_empty_content_reports_missing_opening() -> None:
    response = await analisar_sped(" \n ")

    assert response.resumo is not None
    assert response.resumo.total_registros == 0
    assert response.resumo.tipos_registros == {}
    assert "Registro 0000" in response.erros[0]


async def test_listar_registros_sped_strips_requested_record_type() -> None:
    content = (
        "|C100|0|1|55|00|123|31012024|100.00|\n|C100|0|1|55|00|124|31012024|250.00|\n|9999|3|\n"
    )

    records = await listar_registros_sped(content, " c100 ")

    assert [record["registro"] for record in records] == ["C100", "C100"]
    assert records[0]["raw"] == "|C100|0|1|55|00|123|31012024|100.00|"


async def test_contribuicoes_original() -> None:
    response = await analisar_sped(
        "|0000|006|0|||01012026|31012026|INDUSTRIA TESTE LTDA|11222333000181|RS|4311700||00|0|"
    )
    assert response.tipo_sped == "EFD-Contribuicoes"
    info = response.abertura
    assert (info.nome_empresarial, info.cnpj, info.uf) == (
        "INDUSTRIA TESTE LTDA",
        "11222333000181",
        "RS",
    )
    assert info.cpf is None and info.ie is None and info.ind_perfil is None
    assert info.ind_nat_pj == "00"
    assert info.periodo_inicial.isoformat() == "2026-01-01"
    assert response.resumo.periodo_final.isoformat() == "2026-01-31"


async def test_icms_substituta() -> None:
    response = await analisar_sped(
        "|0000|020|1|01012026|31012026|INDUSTRIA TESTE LTDA|11222333000181||RS|0012345678|4311700|123||A|0|"
    )
    assert response.tipo_sped == "EFD-ICMS-IPI"
    info = response.abertura
    assert info.tipo_escrituracao == "1"
    assert info.indicador_situacao is None and info.num_rec_scp is None
    assert info.im == "123" and info.suframa is None and info.ind_perfil == "A"
    assert response.resumo.periodo_inicial.isoformat() == "2026-01-01"
    assert info.periodo_final.isoformat() == "2026-01-31"


async def test_abertura_truncada_nao_inventa_tipo() -> None:
    response = await analisar_sped("|0000|006|0|||01012026|31012026|")
    assert response.tipo_sped == "Desconhecido"
    assert response.abertura is None and response.avisos
