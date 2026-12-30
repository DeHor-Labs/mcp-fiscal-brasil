from unittest.mock import patch

import pytest

from mcp_fiscal_brasil._core.errors import FiscalNotFoundError
from mcp_fiscal_brasil.cnpj.schemas import CNPJResponse
from mcp_fiscal_brasil.empresa.client import EmpresaClient
from mcp_fiscal_brasil.simples.schemas import SimplesStatus


@pytest.fixture
def client():
    return EmpresaClient()


@pytest.mark.asyncio
async def test_get_empresa_success(client):
    with (
        patch("mcp_fiscal_brasil.cnpj.client.CNPJClient.consultar") as mock_cnpj,
        patch("mcp_fiscal_brasil.simples.client.SimplesClient.get_simples_status") as mock_simples,
    ):
        mock_cnpj.return_value = CNPJResponse(
            cnpj="123",
            razao_social="Teste",
            situacao_cadastral="ATIVA",
            origem="ReceitaWS",
            natureza_juridica="Teste",
        )
        mock_simples.return_value = SimplesStatus(cnpj="123", simples_nacional=True, mei=True)

        result = await client.get_empresa("123")
        assert result.cnpj == "123"
        assert result.razao_social == "Teste"
        assert result.simples_nacional is True
        assert result.mei is True


@pytest.mark.asyncio
async def test_get_empresa_cnpj_not_found(client):
    with (
        patch("mcp_fiscal_brasil.cnpj.client.CNPJClient.consultar") as mock_cnpj,
        patch("mcp_fiscal_brasil.simples.client.SimplesClient.get_simples_status"),
    ):
        mock_cnpj.side_effect = FiscalNotFoundError("Not found", "Resource", "unknown")
        with pytest.raises(FiscalNotFoundError):
            await client.get_empresa("123")


@pytest.mark.asyncio
async def test_get_empresa_simples_fails(client):
    with (
        patch("mcp_fiscal_brasil.cnpj.client.CNPJClient.consultar") as mock_cnpj,
        patch("mcp_fiscal_brasil.simples.client.SimplesClient.get_simples_status") as mock_simples,
    ):
        mock_cnpj.return_value = CNPJResponse(
            cnpj="123",
            razao_social="Teste",
            situacao_cadastral="ATIVA",
            origem="ReceitaWS",
            natureza_juridica="Teste",
        )
        mock_simples.side_effect = FiscalNotFoundError("Not found", "Resource", "unknown")

        result = await client.get_empresa("123")
        assert result.cnpj == "123"
        assert result.simples_nacional is None
        assert result.mei is None
        assert result.simples_confirmado is False


@pytest.mark.parametrize("confirmada", [False, True])
async def test_empresa_distingue_negativa_de_fonte_indisponivel(client, confirmada):
    with (
        patch.object(client.cnpj_client, "consultar") as cnpj,
        patch.object(client.simples_client, "get_simples_status") as simples,
    ):
        cnpj.return_value = CNPJResponse(
            cnpj="123",
            razao_social="Teste",
            situacao_cadastral="ATIVA",
            origem="ReceitaWS",
            natureza_juridica="Teste",
        )
        simples.return_value = SimplesStatus(
            cnpj="123", simples_nacional=False, mei=False, fonte_confirmada=confirmada
        )
        result = await client.get_empresa("123")
    assert result.simples_confirmado is confirmada
    assert result.simples_nacional is (False if confirmada else None)
    assert result.mei is (False if confirmada else None)


async def test_compliance_404_nao_produz_achado_de_nao_optante():
    from mcp_fiscal_brasil.agentic.compliance import analyze_cnpj_compliance

    with (
        patch("mcp_fiscal_brasil.cnpj.client.CNPJClient.consultar") as cnpj,
        patch("mcp_fiscal_brasil.simples.client.SimplesClient.get_simples_status") as simples,
    ):
        cnpj.return_value = CNPJResponse(
            cnpj="11222333000181",
            razao_social="Teste",
            situacao_cadastral="ATIVA",
            origem="ReceitaWS",
            natureza_juridica="Teste",
        )
        simples.return_value = SimplesStatus(
            cnpj="11222333000181", simples_nacional=False, mei=False, fonte_confirmada=False
        )
        report = await analyze_cnpj_compliance("11222333000181")
    assert "Simples Nacional" not in report.fontes_consultadas
    assert not any(a.categoria == "regime_tributario" for a in report.achados)


@pytest.mark.parametrize("falha", [TimeoutError, {}, {"optante": False}])
async def test_fonte_incompleta_explica_nulos_via_mcp(falha):
    from fastmcp import Client, FastMCP

    from mcp_fiscal_brasil.empresa._tools import register

    app = FastMCP("Teste")
    register(app)
    with (
        patch("mcp_fiscal_brasil.cnpj.client.CNPJClient.consultar") as cnpj,
        patch("mcp_fiscal_brasil._core.http.HTTPClient.get") as get,
    ):
        cnpj.return_value = CNPJResponse(
            cnpj="11222333000181",
            razao_social="Teste",
            situacao_cadastral="ATIVA",
            origem="ReceitaWS",
            natureza_juridica="Teste",
        )
        if isinstance(falha, dict):
            get.return_value = falha
        else:
            get.side_effect = falha
        async with Client(app) as client:
            resposta = await client.call_tool(
                "consultar_empresa_completa", {"cnpj": "11222333000181"}
            )
    dados = resposta.structured_content
    assert dados["simples_confirmado"] is False
    assert dados["simples_nacional"] is None and dados["mei"] is None


@pytest.mark.parametrize("opcao", [True, False, None])
async def test_cadastro_e_compliance_reutilizam_brasilapi(client, opcao):
    from mcp_fiscal_brasil.agentic.compliance import analyze_cnpj_compliance

    with (
        patch(
            "mcp_fiscal_brasil.cnpj.client.cpfcnpj_provider.provedor_configurado",
            return_value=False,
        ),
        patch("mcp_fiscal_brasil._core.http.HTTPClient.get") as get,
    ):
        get.return_value = {
            "descricao_situacao_cadastral": "ATIVA",
            "razao_social": "Teste",
            "opcao_pelo_simples": opcao,
            "opcao_pelo_mei": None,
        }
        empresa = await client.get_empresa("11222333000181")
        assert empresa.simples_nacional is opcao and empresa.mei is None
        get.assert_awaited_once_with("/cnpj/v1/11222333000181")
        get.reset_mock()
        report = await analyze_cnpj_compliance("11222333000181")
        get.assert_awaited_once_with("/cnpj/v1/11222333000181")
        assert any(a.categoria == "regime_tributario" for a in report.achados) is (opcao is False)
