"""Tests for CNPJ client response parsing edge cases."""

from mcp_fiscal_brasil.cnpj.client import CNPJClient


def test_parse_brasil_api_handles_null_collections_and_invalid_date() -> None:
    client = CNPJClient()

    response = client._parse_brasil_api(
        {
            "razao_social": "EMPRESA TESTE LTDA",
            "descricao_situacao_cadastral": "ATIVA",
            "natureza_juridica": "206-2 - Sociedade Empresaria Limitada",
            "cnaes_secundarios": None,
            "qsa": None,
            "data_inicio_atividade": "31/01/2024",
        },
        "12345678000195",
    )

    assert response.cnpj == "12345678000195"
    assert response.atividades_secundarias == []
    assert response.qsa == []
    assert response.data_abertura is None


def test_campos_brasilapi_sem_acentos_e_aliases() -> None:
    empresa = CNPJClient()._parse_brasil_api(
        {
            "numero": "99",
            "cnaes_secundarios": [
                {"codigo": 6201501, "descricao": "Software"},
                {"código": 6202300, "descrição": "Programas"},
            ],
            "opcao_pelo_simples": False,
            "opcao_pelo_mei": None,
        },
        "11222333000181",
    )
    assert empresa.endereco.número == "99"
    assert [a.código for a in empresa.atividades_secundarias] == ["6201501", "6202300"]
    assert empresa.simples_nacional is False
    assert empresa.mei is None
