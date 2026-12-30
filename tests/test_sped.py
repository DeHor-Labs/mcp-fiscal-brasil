"""Tests for SPED parsing edge cases."""

from mcp_fiscal_brasil.sped.tools import analisar_sped, listar_registros_sped


async def test_analisar_sped_ignores_blank_lines_in_total_records() -> None:
    content = (
        "|0000|015|0|N||EMPRESA TESTE LTDA|12345678000195||SP|123456789|3550308|||0|01012024|31012024|\n"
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


async def test_analisar_sped_efd_contribuicoes_0000() -> None:
    """EFD Contribuições 0000 (14 campos com DT_INI/DT_FIN e sem CPF/IE) deve
    extrair empresa e período corretamente (issue #147)."""
    content = (
        "|0000|0085|0|0||01012025|31122025|EMPRESA TESTE LTDA|02602509000181|GO|||00|1|\n"
        "|9999|2|\n"
    )

    response = await analisar_sped(content)

    abertura = response.abertura
    assert abertura is not None
    assert abertura.nome_empresarial == "EMPRESA TESTE LTDA"
    assert abertura.cnpj == "02602509000181"
    assert abertura.uf == "GO"
    assert response.resumo is not None
    assert str(response.resumo.periodo_inicial) == "2025-01-01"
    assert str(response.resumo.periodo_final) == "2025-12-31"
    assert response.erros == []


async def test_analisar_sped_efd_icms_ipi_0000_unchanged() -> None:
    """EFD ICMS/IPI 0000 (com CPF/IE e sem datas no início) segue funcionando."""
    content = (
        "|0000|017|0|0|12345678|EMPRESA TESTE LTDA|02602509000181||GO|123456789012|2701106|||3|1|\n"
        "|9999|2|\n"
    )

    response = await analisar_sped(content)

    abertura = response.abertura
    assert abertura is not None
    assert abertura.nome_empresarial == "EMPRESA TESTE LTDA"
    assert abertura.cnpj == "02602509000181"
    assert abertura.uf == "GO"
    assert abertura.ie == "123456789012"
