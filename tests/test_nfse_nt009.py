"""Cobertura da consulta pública e do transporte autenticado de NFS-e."""

import ssl
from collections.abc import Callable
from typing import Any

import httpx
import pytest
from fastmcp import Client

from mcp_fiscal_brasil.nfse import autenticado
from mcp_fiscal_brasil.nfse.autenticado import consultar_nfse_por_chave_autenticada
from mcp_fiscal_brasil.nfse.tools import consultar_adesao_nfse
from mcp_fiscal_brasil.server import app
from mcp_fiscal_brasil.shared.exceptions import RateLimitError
from mcp_fiscal_brasil.shared.rate_limiter import SlidingWindowRateLimiter


async def test_consulta_adesao_pelo_mcp() -> None:
    async with Client(app) as client:
        resultado = await client.call_tool(
            "consultar_adesao_nfse", {"municipio": "  São  Paulo ", "uf": "sp"}
        )
    assert resultado.data["status"] == "encontrado_na_planilha"
    assert resultado.data["municipio"] == "SAO PAULO"
    assert resultado.data["data_referencia"] == "2026-11-24"
    assert resultado.data["aderente_emissor_nacional"] == "Sim"


def test_adesao_adn_e_emissor_sao_distintas() -> None:
    resultado = consultar_adesao_nfse("Acreúna", "GO")
    assert resultado["aderente_adn"] == "Sim"
    assert resultado["aderente_emissor_nacional"] == "Não"


def test_municipio_com_acento_na_planilha_e_localizado() -> None:
    resultado = consultar_adesao_nfse("Boa Esperanca do Norte", "MT")
    assert resultado["status"] == "encontrado_na_planilha"
    assert resultado["municipio"] == "BOA ESPERANÇA DO NORTE"


def test_ausencia_na_planilha_nao_e_nao_adesao() -> None:
    resultado = consultar_adesao_nfse("São Paulo", "AC")
    assert resultado["status"] == "nao_encontrado_na_planilha"
    assert "aderente_adn" not in resultado


@pytest.fixture
def configurar_http(
    monkeypatch: pytest.MonkeyPatch,
) -> Callable[[ssl.SSLContext, int], list[httpx.Request]]:
    monkeypatch.setattr(autenticado, "nfse_limiter", SlidingWindowRateLimiter(5, 10.0))
    cliente_original = httpx.AsyncClient

    def configurar(contexto: ssl.SSLContext, status: int) -> list[httpx.Request]:
        chamadas: list[httpx.Request] = []

        def responder(request: httpx.Request) -> httpx.Response:
            chamadas.append(request)
            return httpx.Response(status, json={"exemplo": "resposta simulada"})

        def cliente(**kwargs: Any) -> httpx.AsyncClient:
            assert kwargs["verify"] is contexto
            assert kwargs["trust_env"] is False
            assert kwargs["follow_redirects"] is False
            return cliente_original(transport=httpx.MockTransport(responder), **kwargs)

        monkeypatch.setattr(httpx, "AsyncClient", cliente)
        return chamadas

    return configurar


@pytest.mark.parametrize("status", [200, 404, 403, 302])
async def test_consulta_autenticada_distingue_resultados(
    configurar_http: Callable[[ssl.SSLContext, int], list[httpx.Request]], status: int
) -> None:
    contexto = ssl.create_default_context()
    chamadas = configurar_http(contexto, status)
    consulta = consultar_nfse_por_chave_autenticada(
        "0" * 50,
        contexto_tls=contexto,
        servico="sefin",
        leiaute="1.01",
        ambiente="producao_restrita",
    )
    if status in (403, 302):
        with pytest.raises(httpx.HTTPStatusError) as erro:
            await consulta
        assert erro.value.response.status_code == status
    else:
        assert await consulta == ({"exemplo": "resposta simulada"} if status == 200 else None)

    assert len(chamadas) == 1
    assert chamadas[0].method == "GET"
    assert str(chamadas[0].url) == (
        "https://sefin.producaorestrita.nfse.gov.br/API/SefinNacional/nfse/" + "0" * 50
    )


async def test_leiaute_sem_contrato_validado_falha_antes_de_abrir_cliente(
    configurar_http: Callable[[ssl.SSLContext, int], list[httpx.Request]],
) -> None:
    contexto = ssl.create_default_context()
    chamadas = configurar_http(contexto, 200)
    with pytest.raises(ValueError, match="ainda não está habilitada"):
        await consultar_nfse_por_chave_autenticada(
            "0" * 50, contexto_tls=contexto, servico="adn", leiaute="1.02", ambiente="producao"
        )
    assert not chamadas


async def test_consulta_limita_repeticoes_por_base_apos_erro(
    configurar_http: Callable[[ssl.SSLContext, int], list[httpx.Request]],
) -> None:
    contexto = ssl.create_default_context()
    chamadas = configurar_http(contexto, 503)
    for _ in range(5):
        with pytest.raises(httpx.HTTPStatusError):
            await consultar_nfse_por_chave_autenticada(
                "0" * 50,
                contexto_tls=contexto,
                servico="sefin",
                leiaute="1.01",
                ambiente="producao",
            )

    with pytest.raises(RateLimitError):
        await consultar_nfse_por_chave_autenticada(
            "1" * 50,
            contexto_tls=contexto,
            servico="sefin",
            leiaute="1.01",
            ambiente="producao",
        )
    assert len(chamadas) == 5

    with pytest.raises(httpx.HTTPStatusError):
        await consultar_nfse_por_chave_autenticada(
            "0" * 50,
            contexto_tls=contexto,
            servico="sefin",
            leiaute="1.01",
            ambiente="producao_restrita",
        )
    assert len(chamadas) == 6
