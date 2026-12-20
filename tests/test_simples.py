from unittest.mock import MagicMock, patch

import pytest

from mcp_fiscal_brasil._core.errors import FiscalHTTPError, FiscalNotFoundError
from mcp_fiscal_brasil.simples.client import SimplesClient


@pytest.fixture
def client():
    return SimplesClient()


@pytest.fixture
def cnpj_digits(cnpj_valido: str) -> str:
    return "".join(c for c in cnpj_valido if c.isdigit())


@pytest.mark.asyncio
async def test_get_simples_status_success_simples_format(client, cnpj_digits):
    with patch("mcp_fiscal_brasil._core.http.HTTPClient.get") as mock_get:
        mock_get.return_value = {
            "simples_nacional": True,
            "mei": False,
            "data_opcao_simples": "2020-01-01",
        }
        result = await client.get_simples_status(cnpj_digits)
        assert result.simples_nacional is True
        assert result.mei is False
        assert result.data_opcao is not None


@pytest.mark.asyncio
async def test_get_simples_status_success_brasilapi_format(client, cnpj_digits):
    with patch("mcp_fiscal_brasil._core.http.HTTPClient.get") as mock_get:
        mock_get.return_value = {
            "simples": {"optante": True, "data_opcao": "2020-01-01"},
            "simei": {"optante": True, "data_opcao": "2020-01-01"},
        }
        result = await client.get_simples_status(cnpj_digits)
        assert result.simples_nacional is True
        assert result.mei is True


@pytest.mark.asyncio
async def test_get_simples_status_404_nao_confirma_regime(client, cnpj_digits):
    """A falta de cadastro não equivale a uma empresa não optante."""
    with patch("mcp_fiscal_brasil._core.http.HTTPClient.get") as mock_get:
        mock_get.side_effect = FiscalHTTPError("Recurso não encontrado", 404, "http://test")
        result = await client.get_simples_status(cnpj_digits)
        assert result.simples_nacional is None
        assert result.mei is None
        assert result.cnpj == cnpj_digits
        assert result.fonte_confirmada is False


@pytest.mark.asyncio
async def test_get_simples_status_aceita_cnpj_alfanumerico(client):
    """CNPJ alfanumerico (IN RFB 2.229/2024) com DVs validos deve bater na API
    em vez de ser rejeitado localmente como 'invalido'."""
    with patch("mcp_fiscal_brasil._core.http.HTTPClient.get") as mock_get:
        mock_get.return_value = {"simples_nacional": True, "mei": False}
        result = await client.get_simples_status("AB123CD0000108")
        assert result.simples_nacional is True
        assert result.cnpj == "AB123CD0000108"
        mock_get.assert_called_once()


@pytest.mark.asyncio
async def test_get_simples_status_cnpj_invalido_nao_bate_na_api(client, cnpj_invalido):
    """CNPJ com digito verificador invalido de fato: FiscalNotFoundError sem
    nenhuma chamada de rede (short-circuit local)."""
    with patch("mcp_fiscal_brasil._core.http.HTTPClient.get") as mock_get:
        with pytest.raises(FiscalNotFoundError):
            await client.get_simples_status(cnpj_invalido)
        mock_get.assert_not_called()


@pytest.mark.asyncio
async def test_get_simples_status_erro_500_propaga(client, cnpj_digits):
    with patch("mcp_fiscal_brasil._core.http.HTTPClient.get") as mock_get:
        mock_get.side_effect = FiscalHTTPError("Erro interno do servidor", 500, "http://test")
        with pytest.raises(FiscalHTTPError) as exc_info:
            await client.get_simples_status(cnpj_digits)
        assert exc_info.value.status_code == 500


@pytest.mark.asyncio
async def test_get_simples_status_timeout_propaga_como_fiscal_error(client, cnpj_digits):
    """Timeout ja chega como FiscalHTTPError (status_code=None) via HTTPClient;
    o client de Simples nao deve engolir isso como 'nao encontrado'."""
    with patch("mcp_fiscal_brasil._core.http.HTTPClient.get") as mock_get:
        mock_get.side_effect = FiscalHTTPError(
            "Falha de comunicação com serviço externo", None, "http://test"
        )
        with pytest.raises(FiscalHTTPError) as exc_info:
            await client.get_simples_status(cnpj_digits)
        assert exc_info.value.status_code is None


@pytest.mark.asyncio
async def test_get_simples_status_valida_offline_sem_chamar_api(client, cnpj_invalido):
    """Garante que a validacao roda antes de instanciar/abrir o HTTPClient."""
    with patch.object(SimplesClient, "_http_client", new=MagicMock()) as mock_http_client:
        with pytest.raises(FiscalNotFoundError):
            await client.get_simples_status(cnpj_invalido)
        mock_http_client.assert_not_called()


async def test_brasilapi_campos_oficiais_e_datas(client, cnpj_digits):
    with patch("mcp_fiscal_brasil._core.http.HTTPClient.get") as get:
        get.return_value = {
            "opcao_pelo_simples": True,
            "opcao_pelo_mei": False,
            "data_opcao_pelo_simples": "2020-01-01",
            "data_exclusao_do_simples": "2021-01-01",
            "data_opcao_pelo_mei": "2019-01-01",
            "data_exclusao_do_mei": "2019-12-31",
        }
        status = await client.get_simples_status(cnpj_digits)
        get.assert_awaited_once_with(f"/cnpj/v1/{cnpj_digits}")
    assert status.simples_nacional is True and status.mei is False
    assert status.data_opcao.isoformat() == "2020-01-01"
    assert status.data_exclusao.isoformat() == "2021-01-01"
    assert status.data_opcao_mei.isoformat() == "2019-01-01"
    assert status.data_exclusao_mei.isoformat() == "2019-12-31"


async def test_simples_confirmado_mei_desconhecido(client, cnpj_digits):
    with patch("mcp_fiscal_brasil._core.http.HTTPClient.get") as get:
        get.return_value = {"opcao_pelo_simples": True, "opcao_pelo_mei": None, "mei": False}
        status = await client.get_simples_status(cnpj_digits)
    assert status.simples_nacional is True and status.mei is None
    assert status.fonte_confirmada is False


@pytest.mark.parametrize("tool", ["consultar_simples_nacional", "consultar_status_mei"])
async def test_mcp_nao_oculta_opcao_desconhecida(tool):
    from fastmcp import Client

    from mcp_fiscal_brasil.server import app

    with patch("mcp_fiscal_brasil._core.http.HTTPClient.get") as get:
        get.return_value = {"opcao_pelo_simples": False, "opcao_pelo_mei": None}
        async with Client(app) as client:
            result = await client.call_tool(tool, {"cnpj": "11222333000181"})
        get.assert_awaited_once_with("/cnpj/v1/11222333000181")
    assert result.structured_content["simples_nacional"] is False
    assert result.structured_content["mei"] is None
