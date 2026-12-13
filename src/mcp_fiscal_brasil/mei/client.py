from mcp_fiscal_brasil._core import FiscalNotFoundError, HTTPClient, get_logger, settings
from mcp_fiscal_brasil._core.errors import FiscalHTTPError
from mcp_fiscal_brasil.shared.validators import normalizar_cnpj

from ..simples.client import status_brasilapi
from .schemas import MEIStatus

logger = get_logger(__name__)


class MEIClient:
    """Cliente para consulta do MEI via BrasilAPI."""

    def _http_client(self) -> HTTPClient:
        return HTTPClient(
            settings.brasilapi_base_url,
            timeout=settings.mcp_fiscal_http_timeout,
            max_retries=settings.mcp_fiscal_max_retries,
            cache_ttl=settings.mcp_fiscal_cache_ttl,
            rate_limit_per_second=settings.mcp_fiscal_rate_limit,
        )

    async def get_mei_status(self, cnpj: str) -> MEIStatus:
        """Consulta o status MEI de um CNPJ."""
        cnpj_clean = normalizar_cnpj(cnpj)
        logger.info("mei_status_started", cnpj_prefixo=cnpj_clean[:8])
        async with self._http_client() as client:
            try:
                data = await client.get(f"/cnpj/v1/{cnpj_clean}")
            except FiscalHTTPError as exc:
                if exc.status_code == 404:
                    raise FiscalNotFoundError("CNPJ não encontrado", "CNPJ", cnpj_clean) from exc
                raise
        status = status_brasilapi(data, cnpj_clean)
        return MEIStatus(
            cnpj=cnpj_clean,
            mei=status.mei,
            simples_nacional=status.simples_nacional,
            data_opcao_mei=status.data_opcao_mei,
            data_exclusao_mei=status.data_exclusao_mei,
        )
