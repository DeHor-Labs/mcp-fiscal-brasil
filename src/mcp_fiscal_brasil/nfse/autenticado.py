"""Consulta autenticada de NFS-e para integrações locais com certificado próprio."""

import re
import ssl
from typing import Any, Literal, cast

import httpx

from ..shared.rate_limiter import nfse_limiter

Servico = Literal["sefin", "adn"]
Leiaute = Literal["1.01", "1.02"]
Ambiente = Literal["producao", "producao_restrita"]

# Raízes publicadas no catálogo da Plataforma Nacional:
# https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/apis-prod-restrita-e-producao
_BASES: dict[tuple[Servico, Leiaute, Ambiente], str] = {
    ("sefin", "1.01", "producao"): "https://sefin.nfse.gov.br/SefinNacional",
    ("adn", "1.01", "producao"): "https://adn.nfse.gov.br",
    (
        "sefin",
        "1.01",
        "producao_restrita",
    ): "https://sefin.producaorestrita.nfse.gov.br/API/SefinNacional",
    ("adn", "1.01", "producao_restrita"): "https://adn.producaorestrita.nfse.gov.br",
}


async def consultar_nfse_por_chave_autenticada(
    chave_acesso: str,
    *,
    contexto_tls: ssl.SSLContext,
    servico: Servico,
    leiaute: Leiaute,
    ambiente: Ambiente,
) -> dict[str, Any] | None:
    """Consulta por chave com certificado de cliente previamente carregado no contexto TLS.

    O resultado é o JSON do serviço, ou None em HTTP 404. Recusas de acesso e falhas
    de comunicação são erros. Ao exceder o limite local, RateLimitError informa
    a espera em segundos em retry_after. Use apenas com o certificado autorizado.
    """
    if not re.fullmatch(r"[0-9]{50}", chave_acesso):
        raise ValueError("A chave de acesso da NFS-e deve conter 50 dígitos ASCII.")
    if not contexto_tls.check_hostname or contexto_tls.verify_mode != ssl.CERT_REQUIRED:
        raise ValueError("O contexto TLS deve verificar o certificado e o nome do servidor.")
    base_url = _BASES.get((servico, leiaute, ambiente))
    if base_url is None:
        raise ValueError("A combinação de serviço, leiaute e ambiente ainda não está habilitada.")

    await nfse_limiter.acquire(base_url)

    # HTTPX usa o SSLContext tanto para validar o servidor quanto para apresentar
    # o certificado de cliente. https://www.python-httpx.org/advanced/ssl/#client-side-certificates
    async with httpx.AsyncClient(
        verify=contexto_tls, trust_env=False, follow_redirects=False, timeout=20.0
    ) as client:
        resposta = await client.get(f"{base_url}/nfse/{chave_acesso}")
        if resposta.status_code == 404:
            return None
        resposta.raise_for_status()
        dados = resposta.json()
        if not isinstance(dados, dict):
            raise ValueError("A API da NFS-e retornou um JSON fora do formato esperado.")
        return cast(dict[str, Any], dados)
