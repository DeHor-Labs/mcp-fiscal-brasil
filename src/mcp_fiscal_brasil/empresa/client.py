from mcp_fiscal_brasil._core import get_logger
from mcp_fiscal_brasil.cnpj.client import CNPJClient
from mcp_fiscal_brasil.cnpj.schemas import CNPJResponse
from mcp_fiscal_brasil.simples.client import SimplesClient

from .schemas import EmpresaInfo

logger = get_logger(__name__)


async def indicadores_regime(
    empresa: CNPJResponse, cliente: SimplesClient
) -> tuple[bool | None, bool | None, str | None]:
    """Retorna Simples, MEI e a fonte complementar que forneceu algum indicador."""
    simples, mei = empresa.simples_nacional, empresa.mei
    if empresa.origem == "BrasilAPI" or (simples is not None and mei is not None):
        return simples, mei, None
    try:
        status = await cliente.get_simples_status(empresa.cnpj)
    except Exception as exc:
        logger.warning(
            "empresa_simples_fetch_failed", cnpj_prefixo=empresa.cnpj[:8], error=type(exc).__name__
        )
        return simples, mei, None
    if (
        not status.fonte_confirmada
        and status.simples_nacional is not None
        and status.mei is not None
    ):
        # Respostas legadas de 404 continham dois falsos sem confirmação.
        return simples, mei, None
    complementou = (simples is None and status.simples_nacional is not None) or (
        mei is None and status.mei is not None
    )
    return (
        simples if simples is not None else status.simples_nacional,
        mei if mei is not None else status.mei,
        "BrasilAPI" if complementou else None,
    )


class EmpresaClient:
    """Cliente que compõe dados de CNPJ e Simples Nacional."""

    def __init__(self) -> None:
        self.cnpj_client = CNPJClient()
        self.simples_client = SimplesClient()

    async def get_empresa(self, cnpj: str) -> EmpresaInfo:
        """Busca dados enriquecidos da empresa cruzando CNPJ e Simples."""
        logger.info("empresa_info_started", cnpj_prefixo=cnpj[:8])

        cnpj_data = await self.cnpj_client.consultar(cnpj)
        simples_nacional, mei, _ = await indicadores_regime(cnpj_data, self.simples_client)

        return EmpresaInfo(
            cnpj=cnpj_data.cnpj,
            razao_social=cnpj_data.razao_social,
            nome_fantasia=cnpj_data.nome_fantasia,
            situacao=cnpj_data.situacao_cadastral,
            porte=cnpj_data.porte,
            natureza_juridica=cnpj_data.natureza_juridica,
            simples_nacional=simples_nacional,
            mei=mei,
            atividade_principal=cnpj_data.atividade_principal,
            atividades_secundarias=cnpj_data.atividades_secundarias,
            endereco=cnpj_data.endereco,
        )
