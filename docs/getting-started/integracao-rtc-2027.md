# Integração fiscal em 2027

Comece com um fluxo de leitura em ambiente de teste. A integração fica mais fácil de validar quando o ERP, a plataforma de pagamentos ou o agente tem um primeiro resultado concreto, como ler totais de IBS e CBS de uma NF-e ou projetar um cenário de transição com premissas explícitas.

## Primeiro teste sem certificado

No seu [cliente MCP](config.md#cliente-mcp), configure o comando `uvx` com o argumento `mcp-fiscal-brasil`. O cliente inicia o servidor local e descobre suas ferramentas. Chame `simular_transicao_reforma_tributaria` com estes argumentos fictícios:

```json
{
  "faturamento_anual": 1200000,
  "setor": "serviços",
  "regime_atual": "Lucro Presumido",
  "aliquota_iss_atual": 3.0
}
```

A resposta traz uma projeção de 2026 a 2033 e as premissas e limitações do cálculo. Preserve esses campos no seu produto. A projeção usa estimativas de referência e serve para comparar cenários. Confirme a obrigação, a vigência e a alíquota aplicável à operação antes de emitir ou apurar tributos. Em homologação, registre a versão do pacote usada. [Cronograma da Receita Federal][cronograma]

Em 2027 e 2028, o cenário padrão considera IBS de 0,10%, dividido igualmente entre estado e município, e CBS com redução de 0,10 ponto percentual sobre a referência estimada. ICMS e ISS seguem integrais. Confira os arts. 344 e 347 da [LC 214/2025](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp214compilado.htm).

## Escolha o fluxo de entrada

| Quem está integrando | Comece com | Como conferir |
| --- | --- | --- |
| ERP ou escritório que recebe NF-e | Envie o XML sintético ou autorizado a `parse_nfe_xml` no campo `xml_content`. A ferramenta lê campos selecionados de IBS, CBS e IS. Alguns valores e alíquotas podem vir vazios mesmo quando o XML tem os grupos oficiais, incluindo o IBS estadual dentro de `IBSCBS/gIBSCBS/gIBSUF` no item. | Compare itens e totais retornados com o XML. A autorização fiscal e a validação das regras do leiaute são verificações próprias. [Módulo de NF-e](../modules/nfe.md) |
| Plataforma de pagamentos ou ERP de serviços | Para tentar a consulta ao ADN com `consultar_nfse`, informe a chave de acesso da NFS-e no campo `numero`, além de `municipio` e `uf`. Município e UF não convertem o número da nota em chave de acesso. O campo `cnpj_prestador` é opcional. [Manual do ADN][adn-consulta] A ferramenta tenta consultar o ADN em produção sem certificado cliente. Se não obtiver a nota, retorna `consulta_manual_necessaria` com orientação para consultar pelo portal correspondente. Para testar a conciliação, simule uma resposta de consulta no seu integrador e combine-a com uma cobrança sintética, sem consultar o ADN. O fluxo de emissão nacional Sefin v2 está em desenvolvimento. | Valide a cobrança e o tomador cadastrado, trate reentregas sem duplicar, obtenha aprovação humana para emissão e vincule a chave ao pedido. [PR de cobertura da NFS-e][nfse-pr] · [Portal NFS-e][nfse] |
| Escritório ou equipe financeira que compara cenários | Use `simular_transicao_reforma_tributaria` para projeção e `compare_tax_regimes` para comparação de regimes. | Guarde entradas, premissas e data da análise com o resultado. [Comparativo de regimes](../agentic/regimes.md) |

Use dados sintéticos no primeiro teste. Para dados fiscais reais, execute em ambiente com controle de acesso e guarde XMLs e certificados no ambiente autorizado do contribuinte. Envie relatos reproduzíveis com a versão do MCP, a ferramenta, o resultado esperado e um exemplo sintético. [Abrir issue no GitHub][issues]

## Marcos oficiais de NF-e e NFC-e

O Portal da NF-e anunciou três etapas de implantação em produção para a **NT 2025.002 v1.60**: 14/12/2026, 22/03/2027 e 26/04/2027. A primeira inclui novos campos no XML e ajustes de validação. Confira a etapa aplicável antes de atualizar o integrador. [Aviso de 04/12/2026][aviso-nfe]

A **v1.61**, publicada em 09/12/2026, traz 11 ajustes de validação com implantação imediata em homologação e em produção. A versão cria a regra `UB122-12`, altera oito e remove duas. As três etapas acima seguem no cronograma. [NT 2025.002 v1.61, cronograma][nt-2025-002-v161]

O Ato Técnico Conjunto nº 14/2026 também aprovou a **NT 2026.011 v1.00**, que consolida os eventos da Reforma Tributária na NF-e e na NFC-e e introduz novos eventos, e a **NT 2026.010 v1.10**, que atualiza o leiaute do DANFE. A cobertura desses eventos e da geração do DANFE está fora do teste de leitura com `parse_nfe_xml`. [Ato nº 14][ato14] · [Eventos][nt-eventos] · [DANFE][nt-danfe]

## Próximas entregas para 2027

| Prioridade | Entrega | Critério de conclusão |
| --- | --- | --- |
| 1 | NFS-e Nacional. Consulta por chave, recuperação por DPS e emissão em produção restrita, com leiaute 1.02 e convivência com 1.01. | Contratos oficiais verificados, nota de teste consultada com certificado autorizado e reconciliação sem duplicidade. [NT 009][nfse] |
| 2 | NF-e e NFC-e. Revisar extração e validação dos grupos da Reforma Tributária contra o leiaute da NT 2025.002 v1.60 e as regras atualizadas na v1.61. | Testes com XMLs sintéticos por versão e regressão para documentos anteriores. Cobertura publicada por operação. [Ato Técnico Conjunto nº 14/2026][ato14] |
| 3 | CT-e e SPED. Mapear os leiautes aplicáveis, começando pelas lacunas de leitura que afetam os integradores. | Cada regra entregue tem fonte oficial, vigência, exemplo sintético e teste de regressão. [Cronograma oficial][cronograma] |

O cronograma tem datas diferentes por documento, operação e perfil. Os portais oficiais são a referência de vigência. A publicação de uma Nota Técnica e a entrega da cobertura correspondente no MCP são marcos distintos.

[cronograma]: https://www.gov.br/receitafederal/pt-br/acesso-a-informacao/acoes-e-programas/reforma-tributaria-do-consumo/orientacoes-da-reforma-tributaria/cronograma
[nfse]: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/documentacao-atual
[nfse-pr]: https://github.com/DeHor-Labs/mcp-fiscal-brasil/pull/215
[ato14]: https://cgibs.gov.br/upload/arquivos/202612/05073640-ato-tecnico-conjunto-atc-14.pdf
[issues]: https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/new/choose
[aviso-nfe]: https://www.nfe.fazenda.gov.br/portal/informe.aspx?AspxAutoDetectCookieSupport=1&ehCTG=false
[nt-eventos]: https://www.nfe.fazenda.gov.br/portal/exibirArquivo.aspx?AspxAutoDetectCookieSupport=1&conteudo=lCYgbVn2A%2FA%3D
[nt-danfe]: https://www.nfe.fazenda.gov.br/portal/exibirArquivo.aspx?AspxAutoDetectCookieSupport=1&conteudo=bKlqICSxX2g%3D
[nt-2025-002-v161]: https://dfe-portal.svrs.rs.gov.br/NFE/DownloadArquivoEstatico/?sistema=NFE&tipoArquivo=3&nomeArquivo=NT_2025.002_v1.61_RTC_NF-e_IBS_CBS_IS.pdf#page=7

[adn-consulta]: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/documentacao-atual/manual-municipios-api-adn-snnfse-v2.0-20251125.pdf/@@download/file#page=3
