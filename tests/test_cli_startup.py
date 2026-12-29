"""Regressões de inicialização em um interpretador sem módulos pré-carregados."""

import json
import subprocess
import sys

import mcp_fiscal_brasil as fiscal


def test_cpf_offline_nao_carrega_clientes() -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            """
import sys
from mcp_fiscal_brasil.cli import main
try:
    main()
finally:
    assert "mcp_fiscal_brasil._core.http" not in sys.modules
    assert "mcp_fiscal_brasil.agentic" not in sys.modules
""",
            "cpf",
            "12345678909",
            "--json",
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == {
        "cpf_formatado": "123.456.789-09",
        "válido": True,
        "digitos_verificadores_ok": True,
    }


def test_exports_publicos() -> None:
    for name in fiscal.__all__:
        assert name in dir(fiscal)
        assert getattr(fiscal, name) is vars(fiscal)[name]
    assert fiscal.validate_cpf("12345678909") is True
