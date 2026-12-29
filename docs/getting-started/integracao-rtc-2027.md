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

Para 2027, a Resolução nº 61/2026 do Senado fixou a referência da CBS em **10,5%**. O IT 2026.002 v2.00 indica **10,4%** para a alíquota padrão da CBS após a redução de 0,10 ponto percentual do art. 347 da LC 214/2025, ressalvados os combustíveis do regime específico. O IBS padrão do biênio tem 0,05% estadual e 0,05% municipal (art. 344). A resolução fixa a referência apenas para 2027. Na versão 0.7.0, o simulador usa **10,5% de CBS e IBS combinados** no cenário padrão de 2027. [Resolução nº 61/2026][res61] · [IT 2026.002 v2.00][it-cbs] · [LC 214/2025][lc214]

Segundo o [comunicado conjunto da Receita Federal e do CGIBS de 24/12/2026](https://www.gov.br/receitafederal/pt-br/assuntos/noticias/2026/dezembro/comunicado-conjunto-receita-federal-do-brasil-2013-rfb-e-comite-gestor-do-ibs-2013-cgibs), o destaque de CBS e IBS nos documentos fiscais segue em caráter de teste até **28/02/2027**, sem recolhimento desses tributos no período. A incidência e a cobrança começam em **01/03/2027**, e o cronograma de obrigatoriedade dos documentos fiscais foi mantido. No cenário padrão, a projeção de 2027 aplica os 10,5% ao faturamento do ano inteiro, incluindo janeiro e fevereiro. O resultado serve para comparar cenários anuais. Para apurar quanto recolher em cada mês, confira a data e o regime da operação.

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

A **NT 2025.002 v1.62**, publicada em 23/12/2026, altera seis regras com aplicação imediata prevista nos dois ambientes: `B25-80`, `UB18-10`, `UB37-10`, `UB56-20`, `UB95a-20` e `UB100-10`. A nota prevê que a produção aceite as alíquotas de 2026 e de 2027 até 28/02/2027 para testes e validação. Consulte a legislação aplicável à operação para definir obrigações e cobrança. [NT 2025.002 v1.62, p. 7][nt-162]

A **NT 2026.011 v1.01**, publicada em 23/12/2026, prevê aplicação imediata dos ajustes nas regras de eventos `2P21-70` e `P23-10`. [NT 2026.011 v1.01][nt-011-v101]

O Ato Técnico Conjunto nº 14/2026 também aprovou a **NT 2026.011 v1.00**, que consolida os eventos da Reforma Tributária na NF-e e na NFC-e e introduz novos eventos, e a **NT 2026.010 v1.10**, que atualiza o leiaute do DANFE. A cobertura desses eventos e da geração do DANFE está fora do teste de leitura com `parse_nfe_xml`. [Ato nº 14][ato14] · [Eventos][nt-eventos] · [DANFE][nt-danfe]

Para validar XML de NF-e, use o **Pacote de Liberação nº 010i v1.03**, publicado em 21/12/2026, no lugar da v1.02. A comparação dos arquivos XSD das duas versões mostra três mudanças: `cIdentProd` passa a aceitar até 500 ocorrências, `vBCIBSCBS` fica opcional no grupo de totais de IBS e CBS, e o cancelamento de evento (110001) aceita o tipo de evento 110300. [Pacote v1.03][pl-010i]

### Imposto Seletivo na NF-e e na NFC-e

Publicada em 18/12/2026, a **NT 2026.013 v1.00** passa a definir os campos e as regras do Imposto Seletivo para os modelos 55 e 65. Nesse tema, ela substitui as versões anteriores da NT 2025.002. O cronograma da nota prevê campos e regras em homologação em **25/01/2027**, novos campos em produção em **02/02/2027** e validações em produção em **15/03/2027**. [Aviso oficial][aviso-is] · [NT 2026.013, p. 3][nt-is]

O **IT 2026.004 v1.00** publica as tabelas `cClassTribIS` (inclui os códigos `CSTIS`) e `NCMIS` (NCM e EXTIPI). O informe prevê as tabelas em homologação em **21/01/2027** e em produção em **02/02/2027**. A integração deve conferir a classificação, a leitura dos grupos de IS por item e a totalização. Use as fontes oficiais para validar a operação. A leitura de XML pelo MCP cobre campos selecionados e não certifica o cumprimento dessas regras. [IT 2026.004][it-is] · [Tabelas oficiais][tabelas-is]

## Importação de bens materiais

O comunicado da Receita Federal e do CGIBS de **24/12/2026**, após acordo judicial, mantém o recolhimento de PIS/COFINS-Importação até **28/02/2027**. A cobrança de CBS, IBS e Imposto Seletivo começa em **01/03/2027**. [Comunicado oficial, seção E][comunicado-dezembro] CBS e IBS na importação têm base de cálculo própria, definida no art. 69. O **Ato Conjunto RFB/CGIBS nº 19/2026**, publicado no site do CGIBS em 22/12/2026, inclui nessa base taxas cobradas até a liberação do bem, como a de Avaliação da Conformidade, a TFPC e as de inspeção agropecuária. O valor vai em campo próprio da DUIMP ou da DIR. [LC 214/2025][lc214] · [Ato nº 19][ato19]

O simulador `calcular_tributos_importacao` cobre a cascata de PIS/COFINS-Importação até **28/02/2027**. Informe `data_fato_gerador` (AAAA-MM-DD) para validar a vigência. Sem a data, o cálculo pressupõe o regime anterior a março. Para datas a partir de **01/03/2027**, a ferramenta retorna um erro de validação com o aviso de limite, sem resultado de cálculo. Trate esse erro na integração e encaminhe a operação para apuração no Siscomex. A consulta de alíquotas também informa o limite dos seus valores de referência.

## NFS-e Digi para plataformas e serviços digitais

A **NT SE/CGNFS-e 011 v1.00**, datada de 11/12 e divulgada em 18/12/2026, apresenta o leiaute preliminar da NFS-e Digi no Anexo X. O foco inicial é streaming nos subitens 1.03, 1.05 e 1.09. O modelo usa ReOps (Reporte de Operação de Consumo) e Protobuf para transmitir lotes e processar cada operação individualmente. A integração da NFS-e convencional segue pelo leiaute da NT 009. Para implementar a Digi, aguarde o manual de integração, as regras de credenciamento, o cronograma e o ambiente de testes anunciados pelo Portal. [Comunicado oficial][aviso-digi] · [NT 011][nt-digi] · [Anexo X][anexo-digi]

## NFS-e Via e crédito de pedágio

A NFS-e Via documenta a exploração de rodovias com cobrança de pedágio. A nota sai sem identificar o tomador. Segundo o guia oficial, o evento de **manifestação do adquirente** é o único meio de associar o CPF ou CNPJ à operação, e as empresas precisam dele para se apropriar dos créditos de IBS e CBS. O recibo da praça (RPV) não é documento fiscal. Ele traz a chave de 50 posições usada na consulta e na manifestação. O Portal republicou o Anexo VI v1.02 em 22/12/2026. [Guia da manifestação, pp. 4 a 8][via-guia]

| Evento | Código | Observação |
| --- | --- | --- |
| Aceite | 203202 | Vincula o CPF ou CNPJ do adquirente à nota |
| Rejeição | 203204 | Exige `cMotivo` de 1 a 8 ou 99. O 99 exige `xMotivoRejeita` |

Para uso manual, a página de links do Portal indica os serviços de [manifestação][via-manifestacao] e de [consulta][via-consulta] na Receita Federal. A integração por API exige certificado ICP-Brasil. A ferramenta `parse_nfse_via_xml`, disponível após a versão 0.6.0, lê offline o XML da nota ou da manifestação e confere o dígito da chave. O MCP não consulta a NFS-e Via no ADN, não valida a assinatura e não envia a manifestação. [Leiaute, Anexo IV v1.00.05][via-leiaute] [Links oficiais][via-links]

O CPF no campo de documento do adquirente sai mascarado. No nome e na justificativa, a ocultação cobre os formatos mais comuns, e um CPF escrito de outro jeito pode aparecer. O nome do adquirente e a placa do veículo saem visíveis e chegam ao modelo que chamou a ferramenta. Até agora, a leitura só foi testada com XML fictício, montado a partir do leiaute oficial.

## Próximas entregas para 2027

| Prioridade | Entrega | Critério de conclusão |
| --- | --- | --- |
| 1 | NFS-e Nacional. Consulta por chave, recuperação por DPS e emissão em produção restrita, com leiaute 1.02 e convivência com 1.01. | Contratos oficiais verificados, nota de teste consultada com certificado autorizado e reconciliação sem duplicidade. [NT 009][nfse] |
| 2 | NF-e e NFC-e. Revisar extração e validação de IBS e CBS conforme a [NT 2025.002 v1.62][nt-162]. Para Imposto Seletivo, usar a [NT 2026.013 v1.00][nt-is] e o [IT 2026.004 v1.00][it-is]. | Testes com XMLs sintéticos por versão e regressão para documentos anteriores. Cobertura publicada por operação. [Ato Técnico Conjunto nº 14/2026][ato14] |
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

[aviso-is]: https://www.nfe.fazenda.gov.br/PORTAl/informe.aspx?AspxAutoDetectCookieSupport=1&Informe=Cd5xq2ZVuEg%3D&ehCTG=false
[nt-is]: https://www.nfe.fazenda.gov.br/portal/exibirArquivo.aspx?AspxAutoDetectCookieSupport=1&conteudo=BEIigWk%2BJUg%3D#page=3
[it-is]: https://www.nfe.fazenda.gov.br/portaL/exibirArquivo.aspx?AspxAutoDetectCookieSupport=1&conteudo=7%2FpL4JcNqWM%3D#page=3
[tabelas-is]: https://www.nfe.fazenda.gov.br/PORTAl/listaConteudo.aspx?AspxAutoDetectCookieSupport=1&tipoConteudo=%2FNJarYc9nus%3D
[pl-010i]: https://www.nfe.fazenda.gov.br/portal/exibirArquivo.aspx?conteudo=2ZYbFrRFKL8%3D
[lc214]: https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp214compilado.htm
[ato19]: https://www.cgibs.gov.br/upload/arquivos/202612/22064506-ato-conjunto-rfb-cgibs-19-18-12-dou-1.pdf
[via-guia]: https://www.gov.br/nfse/pt-br/nfs-e-via/documentacao-tecnica/manuais-e-anexos/anexo-vi-guia-para-manifestacao-do-adquirente-v-01-02-1.pdf/@@display-file/file#page=4
[via-leiaute]: https://www.gov.br/nfse/pt-br/nfs-e-via/documentacao-tecnica/manuais-e-anexos/anexo-iv-leiautesrn_adn-snnfsevia_v1-00-05.xlsx/@@download/file
[via-links]: https://www.gov.br/nfse/pt-br/nfs-e-via/links
[via-manifestacao]: https://servicos.receitafederal.gov.br/servico/nfsevia-manifestacao
[via-consulta]: https://servicos.receitafederal.gov.br/servico/nfsevia-consulta
[aviso-digi]: https://www.gov.br/nfse/pt-br/noticias/nfs-e-nacional-publica-nota-tecnica-no-011-2026-com-o-novo-modelo-para-plataformas-e-servicos-digitais
[nt-digi]: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/rtc/nt-011-se-cgnfse-v1-0.pdf/@@display-file/file
[anexo-digi]: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/rtc/anexo_x-snnfsedigi-v1-00-1.xlsx/@@download/file

[res61]: https://legis.senado.gov.br/norma/44612226/publicacao/44616287
[it-cbs]: https://dfe-portal.svrs.rs.gov.br/DFE/DownloadArquivoEstatico/?sistema=DFE&tipoArquivo=16&nomeArquivo=IT+2026.002+v.2.00+-+Tabela+de+Aliquotas+da+CBS.pdf#page=4
[nt-162]: https://dfe-portal.svrs.rs.gov.br/NFE/DownloadArquivoEstatico/?sistema=NFE&tipoArquivo=3&nomeArquivo=NT_2025.002_v1.62_RTC_NF-e_IBS_CBS_IS_261223_1900.pdf#page=7
[nt-011-v101]: https://dfe-portal.svrs.rs.gov.br/NFE/DownloadArquivoEstatico/?sistema=NFE&tipoArquivo=3&nomeArquivo=NT_2026.011_v1.01_Eventos_RTC_261223_1230.pdf

[comunicado-dezembro]: https://www.gov.br/receitafederal/pt-br/assuntos/noticias/2026/dezembro/comunicado-conjunto-receita-federal-do-brasil-2013-rfb-e-comite-gestor-do-ibs-2013-cgibs
