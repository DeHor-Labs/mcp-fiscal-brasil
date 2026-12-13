import assert from "node:assert/strict";
import test from "node:test";

import { compareRegimes } from "../dist/index.js";

test("omite a economia quando o enquadramento no MEI não foi confirmado", async () => {
  const resultado = await compareRegimes({ faturamento: 60_000, setor: "comércio" });
  assert.equal(resultado.melhor_opcao, "indeterminado");
  assert.equal(resultado.economia_anual_vs_pior, undefined);
});

test("mantém economia numérica para cenário determinado", async () => {
  const resultado = await compareRegimes({ faturamento: 500_000, setor: "servicos", folha: 180_000 });
  assert.equal(resultado.melhor_opcao, "simples_nacional");
  assert.ok(Number.isFinite(resultado.economia_anual_vs_pior));
});
