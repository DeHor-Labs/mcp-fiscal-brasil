"""MCP Fiscal Brasil - Servidor MCP e SDK Python para o sistema fiscal brasileiro."""

from importlib import import_module
from typing import TYPE_CHECKING, Any

__version__ = "0.6.0"
__author__ = "Nikolas de Hor"
__description__ = (
    "Servidor MCP para integrar IAs com o sistema fiscal brasileiro. "
    "Consulte CNPJ, NFe, NFSe, SPED, eSocial e mais via linguagem natural."
)

# Preserve as assinaturas para os analisadores sem iniciar o SDK no CLI offline.
if TYPE_CHECKING:
    # SDK publica - disponível como `from mcp_fiscal_brasil import FiscalBrasil`
    from .cep import CEPClient, Endereco, validate_cep
    from .certidoes import (
        CertidaoURL,
        get_cndt_url,
        get_fgts_url,
        get_pgfn_url,
        validate_cpf_for_certificate,
    )

    # Novos módulos (Fase 2)
    from .cnae import CNAEActivity, CNAEClass, CNAEClient
    from .cpf import CPFValidation, unformat_cpf
    from .empresa import EmpresaClient, EmpresaInfo
    from .ibge import Estado, IBGEClient, Municipio
    from .mei import MEIClient, MEIStatus
    from .sdk import FiscalBrasil

    # Validadores offline - disponível como `from mcp_fiscal_brasil import validate_cpf`
    from .shared.validators import (
        format_chave_nfe,
        format_cnpj,
        format_cpf,
        validate_chave_nfe,
        validate_cnpj,
        validate_cpf,
    )
    from .simples import SimplesClient, SimplesStatus

__all__ = [
    "CEPClient",
    "CNAEActivity",
    "CNAEClass",
    "CNAEClient",
    "CPFValidation",
    "CertidaoURL",
    "EmpresaClient",
    "EmpresaInfo",
    "Endereco",
    "Estado",
    "FiscalBrasil",
    "IBGEClient",
    "MEIClient",
    "MEIStatus",
    "Municipio",
    "SimplesClient",
    "SimplesStatus",
    "format_chave_nfe",
    "format_cnpj",
    "format_cpf",
    "get_cndt_url",
    "get_fgts_url",
    "get_pgfn_url",
    "unformat_cpf",
    "validate_cep",
    "validate_chave_nfe",
    "validate_cnpj",
    "validate_cpf",
    "validate_cpf_for_certificate",
]

_MODULES = {
    "CEPClient": ".cep",
    "CNAEActivity": ".cnae",
    "CNAEClass": ".cnae",
    "CNAEClient": ".cnae",
    "CPFValidation": ".cpf",
    "CertidaoURL": ".certidoes",
    "EmpresaClient": ".empresa",
    "EmpresaInfo": ".empresa",
    "Endereco": ".cep",
    "Estado": ".ibge",
    "FiscalBrasil": ".sdk",
    "IBGEClient": ".ibge",
    "MEIClient": ".mei",
    "MEIStatus": ".mei",
    "Municipio": ".ibge",
    "SimplesClient": ".simples",
    "SimplesStatus": ".simples",
    "format_chave_nfe": ".shared.validators",
    "format_cnpj": ".shared.validators",
    "format_cpf": ".shared.validators",
    "get_cndt_url": ".certidoes",
    "get_fgts_url": ".certidoes",
    "get_pgfn_url": ".certidoes",
    "unformat_cpf": ".cpf",
    "validate_cep": ".cep",
    "validate_chave_nfe": ".shared.validators",
    "validate_cnpj": ".shared.validators",
    "validate_cpf": ".shared.validators",
    "validate_cpf_for_certificate": ".certidoes",
}


def __getattr__(name: str) -> Any:
    module = _MODULES.get(name)
    if module is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    value = getattr(import_module(module, __name__), name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted(set(globals()).union(__all__))
