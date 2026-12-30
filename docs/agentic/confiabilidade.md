# Conferência dos simuladores

O MCP Fiscal roda com `mcp-fiscal-brasil`. O módulo de capacidade da equipe roda separadamente com `mcp-escalas-brasil`. Para conectar ambos ao Atlas, use `MCP_INCLUIR_ESCALAS=1 mcp-fiscal-brasil`. A variável é opcional. O catálogo fiscal padrão permanece com 45 ferramentas.

## Reforma

Em `simular_transicao_reforma_tributaria`, use o caso de controle abaixo.

```json
{"faturamento_anual":1000000,"setor":"comércio","regime_atual":"Lucro Real"}
```

Em 2027 e 2028 o modelo aplica 0,05% de IBS estadual e 0,05% municipal. Com ICMS de 12% no exemplo, a CBS padrão de 10,4% em 2027 resulta em carga total estimada de 22,5%, ou R$ 225.000 antes de créditos. Em 2028, o modelo usa CBS estimada de 8,7%, com carga total de 20,8%, ou R$ 208.000 antes de créditos. Consulte o [guia da transição](../getting-started/integracao-rtc-2027.md) para as fontes oficiais da alíquota de 2027 e as premissas de vigência. Não some as parcelas brutas ao total novamente. A redução proporcional do ICMS e do ISS começa em 2029. O aumento proporcional do IBS usado no modelo é uma hipótese, não uma alíquota oficial. O cenário de 2026 pressupõe compensação integral ou dispensa. Não apura DAS, créditos, benefícios ou combustíveis em regime específico.

Confira a [LC 214, arts. 343 a 348](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp214.htm) e a [EC 132, ADCT arts. 125 a 130](https://www.planalto.gov.br/ccivil_03/constituicao/emendas/emc/emc132.htm). O leitor de XML aceita os grupos aninhados do [PL 010g v1.03](https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=BMPFMBoln3w%3D) e os formatos simplificados anteriores. A leitura de campos não certifica a validade fiscal da nota.

## Capacidade da equipe

`simular_escalas` compara 6x1, 5x2 e 4x3 por até 366 dias. Para conferir o exemplo do Atlas, use

```json
{"data_inicio":"2026-12-07","dias":7,"minutos_por_turno":420,"trabalhadores":4}
```

Os resultados de capacidade são 168, 140 e 112 horas, respectivamente. A ferramenta considera o mesmo início de ciclo e os mesmos minutos efetivos por turno. Não calcula folha nem determina a legalidade de uma jornada.

## Dados de origem e limitações

- Consulte [regimes](regimes.md) para conferir DAS, Fator R e as hipóteses de exportação.
- O cliente consulta [CNPJ da BrasilAPI](https://github.com/BrasilAPI/BrasilAPI/blob/main/pages/docs/doc/cnpj.json). Um indicador desconhecido não prova ausência de enquadramento. Confira a confirmação de origem e os campos nulos. A busca de subclasses usa [CNAE do IBGE](https://servicodados.ibge.gov.br/api/docs/cnae).
- O SPED diferencia as aberturas da [EFD Contribuições](https://www.gov.br/sped/pt-br/assuntos/escrituracoes-digitais/efd-contribuicoes/manuais/guia_pratico_efd_contribuicoes_versao_1_35-18_06_2021.pdf) e da [EFD ICMS/IPI](https://www.gov.br/sped/pt-br/assuntos/escrituracoes-digitais/efd-icms-ipi/manuais-e-documentos-tecnicos/guia-pratico-da-efd-icms-ipi-3-2.2/@@display-file/file). Envie um arquivo por empresa e competência. VL_CONT_PER não é necessariamente o valor a recolher. Consulte as inconsistências antes de usar os totais.

## Acompanhamento

O fluxo de conferência verifica semanalmente o texto consolidado das LC 123 e 214 na Câmara quando instalado na branch padrão. Para executar localmente use `python scripts/conferir_legislacao.py` com curl instalado. A execução falha se o texto normalizado mudou ou se a fonte estiver indisponível. Antes de alterar o hash, confira a publicação e a vigência, revise as fórmulas e os testes afetados e registre a data da revisão em PR. O fluxo não muda cálculos automaticamente. Uma diferença pode refletir apenas edição da página. Demais atos e notas técnicas exigem conferência separada.

O sumário SPED agora inclui `versao_metricas: 2`. Nessa versão, `regime_pis_cofins` segue o código oficial do registro 0110 e os totais de PIS e Cofins usam `VL_CONT_PER`. Ao comparar séries históricas, separe sumários antigos sem versão das métricas da versão 2.
