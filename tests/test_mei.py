from unittest.mock import patch

import pytest

from mcp_fiscal_brasil._core.errors import FiscalHTTPError, FiscalNotFoundError
from mcp_fiscal_brasil.mei.client import MEIClient


@pytest.fixture
def client():
    return MEIClient()


@pytest.mark.asyncio
async def test_get_mei_status_success(client):
    with patch("mcp_fiscal_brasil._core.http.HTTPClient.get") as mock_get:
        mock_get.return_value = {"simples": {"optante": True}, "simei": {"optante": True}}
        result = await client.get_mei_status("123")
        assert result.mei is True
        assert result.simples_nacional is True


@pytest.mark.asyncio
async def test_get_mei_status_fallback_format(client):
    with patch("mcp_fiscal_brasil._core.http.HTTPClient.get") as mock_get:
        mock_get.return_value = {"mei": False, "simples_nacional": False}
        result = await client.get_mei_status("123")
        assert result.mei is False
        assert result.simples_nacional is False


@pytest.mark.asyncio
async def test_get_mei_status_not_found(client):
    with patch("mcp_fiscal_brasil._core.http.HTTPClient.get") as mock_get:
        mock_get.side_effect = FiscalHTTPError("Not found", 404, "http://test")
        with pytest.raises(FiscalNotFoundError):
            await client.get_mei_status("123")


@pytest.mark.parametrize(
    "dados", [{}, {"optante": True}, {"opcao_pelo_mei": None}, {"opcao_pelo_mei": "false"}]
)
async def test_mei_fonte_sem_confirmacao(client, dados):
    with patch("mcp_fiscal_brasil._core.http.HTTPClient.get") as get:
        get.return_value = dados
        status = await client.get_mei_status("11222333000181")
    assert status.mei is None and status.simples_nacional is None


async def test_mei_campos_oficiais(client):
    with patch("mcp_fiscal_brasil._core.http.HTTPClient.get") as get:
        get.return_value = {
            "opcao_pelo_simples": True,
            "opcao_pelo_mei": False,
            "data_opcao_pelo_mei": "2020-02-01",
            "data_exclusao_do_mei": "2024-01-01",
        }
        status = await client.get_mei_status("11.222.333/0001-81")
        get.assert_awaited_once_with("/cnpj/v1/11222333000181")
    assert status.mei is False and status.simples_nacional is True
    assert status.data_opcao_mei.isoformat() == "2020-02-01"
    assert status.data_exclusao_mei.isoformat() == "2024-01-01"
