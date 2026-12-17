# compare_tax_regimes

Compare o MEI comum, Simples Nacional, Lucro Presumido e Lucro Real com uma estimativa anual de referência para 2026. A simulação pressupõe faturamento uniforme, uma atividade, um mercado e doze meses completos. O contador deve confirmar o enquadramento, os encargos e os ajustes antes de qualquer decisão.

## Exemplo de serviços

```bash
mcp-fiscal regimes --faturamento 450000 --setor serviços --estimar-custo-fator-r --json
```

Com folha inicial zero, o DAS estimado pelo Anexo V é R$ 77.850. Para simular o Anexo III, o exemplo usa um novo pró-labore mensal de R$ 10.500 durante doze meses. O DAS cai para R$ 43.110. Depois de descontar INSS e IRRF estimados do sócio, a diferença anual é R$ 2.883,72. A economia pode ser negativa, especialmente na exportação.

## Entradas

O MCP e a função Python recebem os campos abaixo. O endpoint GET `/v1/agentic/regimes` aceita os mesmos nomes na consulta. No CLI, use `--faturamento`, `--setor` e `--folha`. Para os demais campos, troque sublinhados por hífens.

| Campo | Interpretação |
|---|---|
| `faturamento_anual` | Receita em reais, também usada como receita bruta acumulada nos 12 meses anteriores (RBT12). |
| `setor` | `comércio`, `indústria` ou `serviços`. |
| `folha_pagamento_anual` | Folha elegível ao Fator R, em reais, incluindo os encargos aplicáveis. Omissão equivale a zero. |
| `anexo_servicos` | `fator_r` por padrão. Para atividade sujeita à regra, folha/RBT12 a partir de 28% leva ao III e abaixo disso ao V. Use `III` ou `IV` para atividades de anexo fixo. |
| `exportacao_servicos` | Por padrão falso. Ative somente com a totalidade da receita qualificada para desoneração de ISS, PIS e Cofins, após confirmar tomador e resultado no exterior e ingresso de divisas. O recebimento do exterior sozinho é insuficiente. Receitas mistas estão fora do modelo. |
| `aliquota_iss` | Percentual municipal para serviços no Presumido e no Real, 5 por padrão. Informe 2 para 2% ou zero quando a não incidência estiver confirmada. Não altera a partilha do Simples. |
| `margem_lucro_real` | Margem tributável estimada de 0 a 100, com padrão de 15%. |
| `estimar_custo_fator_r` | Por padrão falso. Para atividade no Anexo V, simula alcançar o III com um novo pró-labore. |

## Leitura da resposta

- `opcoes` ordena as estimativas da empresa. O indicador `aplicavel` verifica apenas o limite de faturamento. Atividade permitida, vínculos societários, benefícios e obrigações específicas exigem análise individual.
- `simples` mostra anexo, faixa, alíquota nominal e parcela a deduzir. A alíquota efetiva parte de (RBT12 × alíquota nominal − parcela a deduzir) / RBT12. Na exportação integral qualificada, a estimativa retira a partilha de ISS, PIS e Cofins, inclusive com redistribuição quando o ISS atinge o teto na quinta faixa. O valor anual é arredondado em centavos. Apurações mensais podem divergir.
- `melhor_opcao` pode retornar `indeterminado`, sem estimar `economia_anual_vs_pior`. Isso ocorre quando o MEI seria o mais barato sem confirmação da atividade, quando há CPP fora do DAS no Anexo IV ou quando o Simples, em operação doméstica, supera o [sublimite de R$ 3,6 milhões em 2026](https://www8.receita.fazenda.gov.br/SIMPLESNACIONAL/noticias/noticiacompleta.aspx?id=0603496D-44CE-4997-B59F-D4693AC35165). Nesse último caso é preciso conferir o período do impedimento e o ICMS ou ISS fora da guia. Por exemplo, no comércio com R$ 4,5 milhões, o DAS da sexta faixa é R$ 477 mil (10,6%), sem ICMS externo. Na exportação integral qualificada, o ISS desonerado não impede a comparação. A ressalva sobre CPP no Anexo IV continua válida.
- `fator_r` é um cenário alternativo. Assume um sócio sem outra remuneração nem dependentes, pró-labore constante de pelo menos um salário mínimo, INSS de 11% até o teto e a dedução mensal mais favorável entre INSS e desconto simplificado. A diferença líquida considera só DAS, INSS e IRRF, sem ajuste anual do IRPF. O ranking da empresa continua baseado na folha original.
- `observacoes` e `fontes` registram premissas e referências. O Presumido utiliza as bases gerais de serviços ou comércio/indústria e considera o acréscimo de 10% na presunção sobre o excedente anual de R$ 5 milhões, com CSLL majorada a partir do segundo trimestre de 2026. O Real usa margem informada, sem créditos. Ambos estimam ICMS em 12% nos setores de comércio e indústria, sem apurar encargos da folha, IPI ou regimes especiais. Não há projeção da transição de IBS/CBS nesta ferramenta.

## Referências oficiais

- [LC 123/2006, art. 18 e anexos I a V](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp123.htm) e [LC 224/2025](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp224.htm).
- [LC 116/2003, art. 2º](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp116.htm), [MP 2.158-35, art. 14](https://www.planalto.gov.br/ccivil_03/mpv/2158-35.htm), [Lei 10.637, art. 5º](https://www.planalto.gov.br/ccivil_03/leis/2002/l10637.htm) e [Lei 10.833, art. 6º](https://www.planalto.gov.br/ccivil_03/leis/2003/l10.833.htm).
- [Tabela de IRPF 2026](https://www.gov.br/receitafederal/pt-br/assuntos/meu-imposto-de-renda/tabelas/2026), [Portaria DIRBEN 990, art. 107](https://portalin.inss.gov.br/portaria990) e [limites do INSS](https://www.gov.br/inss/pt-br/direitos-e-deveres/inscricao-e-contribuicao/tabela-de-contribuicao-mensal).
