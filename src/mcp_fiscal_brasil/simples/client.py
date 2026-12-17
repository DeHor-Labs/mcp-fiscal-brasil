from datetime import date
from typing import Any

from mcp_fiscal_brasil._core import (
    FiscalNotFoundError,
    HTTPClient,
    get_logger,
    settings,
)
from mcp_fiscal_brasil._core.errors import FiscalHTTPError

from ..shared.validators import normalizar_cnpj, validate_cnpj_qualquer
from .schemas import SimplesStatus

logger = get_logger(__name__)


def _parse_date(valor: Any) -> date | None:
    if not isinstance(valor, str):
        return None
    try:
        return date.fromisoformat(valor[:10])
    except ValueError:
        return None


def status_brasilapi(data: dict[str, Any], cnpj: str) -> SimplesStatus:
    """Lê /cnpj/v1 e aliases legados sem inferir duas opções de um único optante."""
    simples = data.get("simples")
    simei = data.get("simei")
    if not isinstance(simples, dict):
        simples = {}
    if not isinstance(simei, dict):
        simei = {}

    optante = data.get("opcao_pelo_simples", simples.get("optante", data.get("simples_nacional")))
    mei = data.get("opcao_pelo_mei", simei.get("optante", data.get("mei")))
    return SimplesStatus(
        cnpj=cnpj,
        simples_nacional=optante if isinstance(optante, bool) else None,
        mei=mei if isinstance(mei, bool) else None,
        fonte_confirmada=isinstance(optante, bool) and isinstance(mei, bool),
        data_opcao=_parse_date(
            data.get(
                "data_opcao_pelo_simples", simples.get("data_opcao", data.get("data_opcao_simples"))
            )
        ),
        data_exclusao=_parse_date(
            data.get(
                "data_exclusao_do_simples",
                simples.get("data_exclusao", data.get("data_exclusao_simples")),
            )
        ),
        data_opcao_mei=_parse_date(
            data.get("data_opcao_pelo_mei", simei.get("data_opcao", data.get("data_opcao_simei")))
        ),
        data_exclusao_mei=_parse_date(
            data.get(
                "data_exclusao_do_mei", simei.get("data_exclusao", data.get("data_exclusao_simei"))
            )
        ),
    )


class SimplesClient:
    """Cliente para consulta do Simples Nacional via BrasilAPI."""

    def _http_client(self) -> HTTPClient:
        return HTTPClient(
            settings.brasilapi_base_url,
            timeout=settings.mcp_fiscal_http_timeout,
            max_retries=settings.mcp_fiscal_max_retries,
            cache_ttl=settings.mcp_fiscal_cache_ttl,
            rate_limit_per_second=settings.mcp_fiscal_rate_limit,
        )

    async def get_simples_status(self, cnpj: str) -> SimplesStatus:
        """Consulta o status do Simples Nacional e MEI para um CNPJ."""
        cnpj_clean = normalizar_cnpj(cnpj)
        if not validate_cnpj_qualquer(cnpj_clean):
            raise FiscalNotFoundError("CNPJ inválido", "CNPJ", cnpj_clean)

        logger.info("simples_status_started", cnpj_prefixo=cnpj_clean[:8])
        async with self._http_client() as client:
            try:
                data = await client.get(f"/cnpj/v1/{cnpj_clean}")
            except FiscalHTTPError as exc:
                if exc.status_code == 404:
                    # A ausência de cadastro não confirma uma opção negativa.
                    return status_brasilapi({}, cnpj_clean).model_copy(
                        update={"consulta_bem_sucedida": False}
                    )
                raise
        return status_brasilapi(data, cnpj_clean)
