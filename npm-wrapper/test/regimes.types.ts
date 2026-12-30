import type { RegimesComparison } from "../dist/index.js";

declare const resultado: RegimesComparison;
// @ts-expect-error O CLI omite a economia em cenários indeterminados.
resultado.economia_anual_vs_pior.toFixed(2);
resultado.economia_anual_vs_pior?.toFixed(2);
