"""Compare o CLI instalado com duas árvores src, em processos novos e sem rede."""

import json
import os
import subprocess
import sys
from pathlib import Path
from statistics import median
from time import perf_counter


def main() -> None:
    base, candidate = sys.argv[1:]
    envs = [dict(os.environ, PYTHONPATH=str(Path(src).resolve())) for src in (base, candidate)]
    for env in envs:
        subprocess.run(
            [
                sys.executable,
                "-c",
                "import mcp_fiscal_brasil as m, os, pathlib; "
                "assert pathlib.Path(m.__file__).resolve().parents[1] == pathlib.Path(os.environ['PYTHONPATH'])",
            ],
            env=env,
            check=True,
        )

    command = [sys.executable, "-m", "mcp_fiscal_brasil.cli", "cpf", "12345678909", "--json"]
    samples: list[list[float]] = [[], []]
    reference = None
    # Primeiro par para aquecer o cache de arquivos. Inverta a ordem a cada par.
    for pair in range(41):
        for index in (0, 1) if pair % 2 == 0 else (1, 0):
            start = perf_counter()
            result = subprocess.run(command, env=envs[index], capture_output=True, check=True)
            elapsed = (perf_counter() - start) * 1000
            output = result.stdout, result.stderr
            if reference is None:
                reference = output
                if json.loads(result.stdout)["válido"] is not True:
                    raise RuntimeError("Resultado de referência inválido")
            if output != reference:
                raise RuntimeError(f"Saída divergente no par {pair}")
            if pair:
                samples[index].append(elapsed)
            else:
                print(f"Aquecimento {index}: {elapsed:.2f} ms")

    for label, times in zip(("Antes", "Depois"), samples, strict=True):
        print(f"{label}: mediana {median(times):.2f} ms, p95 {sorted(times)[37]:.2f} ms")
    print(f"Redução: {1 - median(samples[1]) / median(samples[0]):.2%}")
    print(json.dumps({"antes_ms": samples[0], "depois_ms": samples[1]}))


if __name__ == "__main__":
    main()
