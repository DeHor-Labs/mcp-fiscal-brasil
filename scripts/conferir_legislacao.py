"""Detecta mudanças de texto na Câmara sem editar as regras do simulador."""

from __future__ import annotations

import hashlib
import subprocess
from html.parser import HTMLParser

FONTES = {
    "LC 123": (
        "https://www2.camara.leg.br/legin/fed/leicom/2006/leicomplementar-123-14-dezembro-2006-548099-normaatualizada-pl.html",
        "0792813b50d27345edbe343027786f9c56de4797715a0eff7239e2038ff69204",
    ),
    "LC 214": (
        "https://www2.camara.leg.br/legin/fed/leicom/2025/leicomplementar-214-16-janeiro-2025-796905-normaatualizada-pl.html",
        "e3094717e002161ec14773fb0c2269b1154f74cdb9337890e49dba0c53819eb1",
    ),
}


class Texto(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.partes: list[str] = []

    def handle_data(self, data: str) -> None:
        self.partes.append(data)


def resumo(documento: bytes) -> str:
    parser = Texto()
    parser.feed(documento.decode("utf-8"))
    parser.close()
    texto = " ".join("".join(parser.partes).split())
    _, marcador, artigos = texto.partition("Art. 1º")
    if not marcador or "Art. 18." not in artigos:
        raise ValueError("Formato da publicação não reconhecido")
    return hashlib.sha256(artigos.encode()).hexdigest()


def main() -> int:
    falhas = 0
    for norma, (url, esperado) in FONTES.items():
        try:
            html = subprocess.check_output(
                [
                    "curl",
                    "--fail",
                    "--silent",
                    "--show-error",
                    "--location",
                    "--proto",
                    "=https",
                    "--retry",
                    "2",
                    "--max-time",
                    "45",
                    "--max-filesize",
                    "12000000",
                    url,
                ]
            )
            atual = resumo(html)
        except (ValueError, subprocess.CalledProcessError, OSError) as exc:
            print(f"{norma} indisponível para conferência. {exc}")
            falhas += 1
            continue
        if atual != esperado:
            print(f"{norma} com texto diferente. Revisar {url} antes de aceitar SHA-256 {atual}.")
            falhas += 1
        else:
            print(f"{norma} sem alteração textual detectada.")
    return int(falhas > 0)


if __name__ == "__main__":
    raise SystemExit(main())
