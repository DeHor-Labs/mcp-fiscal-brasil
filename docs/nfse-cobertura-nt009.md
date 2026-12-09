# NFS-e Nacional: cobertura da NT 009

O Portal da NFS-e confirmou a entrada das releases 1, 2 e 3 em produção em 08/12/2026, por volta das 20h. A Sefin Nacional v2 e o ADN v2 aceitam exclusivamente o leiaute 1.02 da NT 009. Os endereços anteriores continuam atendendo ao leiaute 1.01 (NT 004 e NT 007) durante a transição, com data de desligamento a divulgar. O Emissor Web dos subitens 99.02 a 99.05 tinha previsão de disponibilização até 11/12/2026. [Comunicado de produção][anuncio] · [Cronograma][cronograma] · [Documentação da RTC][rtc]

## Acesso aos quatro contratos de produção

| Serviço | Leiaute | Swagger oficial | Verificação de 09/12/2026 |
| --- | --- | --- | --- |
| Sefin Nacional | 1.01 | [Legado](https://sefin.nfse.gov.br/SefinNacional/docs/index) | HTTP 403 sem certificado cliente |
| Sefin Nacional | 1.02 | [v2](https://sefin.nfse.gov.br/v2/docs/index) | HTTP 403 sem certificado cliente |
| ADN | 1.01 | [Legado](https://adn.nfse.gov.br/docs/index.html) | TLS recusou cliente sem certificado |
| ADN | 1.02 | [v2](https://adn.nfse.gov.br/v2/docs/index.html) | TLS recusou cliente sem certificado |

O catálogo oficial identifica estes endereços como interfaces de documentação. O inventário abaixo usa os métodos documentados nos manuais, com as ressalvas de perfil e ambiente de cada fonte. A lista integral de operações, as raízes de API v2 e os detalhes de autenticação e schemas por operação dependem da exportação OpenAPI dos quatro Swaggers com acesso autorizado. Os manuais de homologação são evidência documental das operações descritas para esse ambiente. A associação exata de cada operação ao Swagger de produção v2 segue em aberto. [Catálogo de APIs][apis] · [Manuais de produção][producao] · [Manuais de homologação][restrita]

## Operações documentadas e cobertura do MCP

Os caminhos são relativos e seguem a grafia documental, com espaços de edição removidos. **P1** é o primeiro grupo de novas ferramentas autenticadas, **P2** é o grupo de conciliação e **P3** reúne operações administrativas. As prioridades detalhadas vêm abaixo.

### Sefin Nacional

| Método e caminho documentado | Manual de produção (legado) | Manual de homologação recente | MCP e prioridade |
| --- | --- | --- | --- |
| `POST /nfse` | Gera a NFS-e a partir da DPS | Trilha de emissão anunciada para a v2 | Sem tool. P1 no piloto, com DPS validada e aprovação humana |
| `GET /nfse/{chaveAcesso}` | Consulta por chave | Consulta por chave | Cliente Python local 1.01 com mTLS. P1 no MCP autenticado |
| `GET /dps/{id}` | Recupera a chave para ator autorizado | Documentado | Sem tool. P2 para recuperação após resposta inconclusiva |
| `HEAD /dps/{id}` | Indica existência com certificado válido | Documentado | Sem tool. P2 para consultar existência sem recuperar a chave |
| `POST /nfse/{chaveAcesso}/eventos` | Registra evento | Documentado | Sem tool. P3 com assinatura, perfis e aprovação |
| `GET /nfse/{chaveAcesso}/eventos` | Lista eventos | Documentado | Sem tool. P2 |
| `GET /nfse/{chaveAcesso}/eventos/{tipoEvento}` | Filtra eventos por tipo | Documentado | Sem tool. P2 |
| `GET /nfse/{chaveAcesso}/eventos/{tipoEvento}/{numSeqEvento}` | Recupera evento específico | Documentado | Sem tool. P2 |
| `GET /parametros_municipais/{codigoMunicipio}/convenio` | Consulta de convênio | O manual recente aponta a família `/parametrizacao` do ADN | Sem tool da API. A consulta pública usa a planilha de adesão |
| `GET /parametros_municipais/{codigoMunicipio}/{codigoServico}` | Parâmetros de serviço | Consultas distintas no ADN | Sem tool. P1 para pré-validação fiscal |
| `GET /parametros_municipais/{codigoMunicipio}/{CPF/CNPJ}` | O manual repete o padrão para retenções e benefícios. Distinguir operações depende do Swagger | Consultas distintas no ADN | Sem tool. P3 |

Fontes: [Manual do Emissor Público para contribuintes, §§1.1–1.4][sefin-legado] · [Manual do Emissor Público para municípios em homologação, §§1.1–1.4][sefin-restrita] · [Comunicado de produção][anuncio].

### ADN

O manual para municípios e o guia de distribuição para contribuintes descrevem perfis distintos. O catálogo publica também [Swagger para municípios](https://adn.nfse.gov.br/municipios/docs/index.html) e [Swagger para contribuintes](https://adn.nfse.gov.br/contribuintes/docs/index.html). As linhas desses manuais ajudam a mapear as operações conhecidas, com presença no Swagger raiz ainda a confirmar. [Catálogo de APIs][apis]

| Método e caminho documentado | Perfil e manuais | MCP e prioridade |
| --- | --- | --- |
| `GET /nfse/{chaveAcesso}` | Municípios, manual de produção e de homologação | `consultar_nfse` legado tenta a rota raiz com o número informado e oferece orientação municipal no fallback. Cliente Python local 1.01 com mTLS para chave de 50 dígitos. P1 |
| `GET /dps/{id}` | Municípios, ambos os manuais. A resposta com a chave depende do ator no documento | Sem tool. P2 |
| `HEAD /dps/{id}` | Municípios, ambos os manuais. Certificado válido | Sem tool. P2 |
| `POST /nfse/{chaveAcesso}/eventos` | Municípios, ambos os manuais | Sem tool. P3 |
| `GET /nfse/{chaveAcesso}/eventos` | Municípios, ambos os manuais | Sem tool. P2 |
| `GET /nfse/{chaveAcesso}/eventos/{tipoEvento}` | Municípios, ambos os manuais | Sem tool. P2 |
| `GET /nfse/{chaveAcesso}/eventos/{tipoEvento}/{numSeqEvento}` | Municípios, ambos os manuais | Sem tool. P2 |
| `POST /DFe/` | Recepção de lote municipal, ambos os manuais | Sem tool. P3 |
| `GET /DFe/{UltimoNSU}` | Distribuição municipal a partir do último NSU, ambos os manuais | Sem tool. P3 |
| `GET /DFe/{NSU}` | Consulta municipal de NSU específico, ambos os manuais. O guia de contribuintes também descreve esta rota em seu próprio perfil, com regras de certificado e procuração | Sem tool. P3 |
| `GET /DFe/PrimeiroNSU/{data}` | Documento municipal de homologação §1.4.2. A versão de produção do manual consultado não lista o caminho | Sem tool. P3 |
| `GET /danfse/{chaveAcesso}` | Municípios, ambos os manuais. Consulta renderiza PDF e o manual trata das permissões de certificado | Sem tool. P2, após consulta estruturada |
| `GET /NFSe/{ChaveAcesso}/Eventos` | Distribuição para contribuintes. A grafia e o perfil são os do guia, sem fundir a linha com a interface municipal | Sem tool. P2 |

Fontes: [Manual do ADN para municípios, produção, §§1.1–1.5][adn-legado] · [Manual do ADN para municípios, homologação, §§1.1–1.5][adn-restrita] · [Manual do ADN para contribuintes, §1.1][adn-contribuinte].

### Serviço de parâmetros municipais do ADN

O catálogo publica um [Swagger separado de parametrização](https://adn.nfse.gov.br/parametrizacao/docs/index.html). O manual municipal de homologação detalha estes métodos. A disponibilidade sem certificado não foi confirmada. As consultas de convênio e de serviços ficam em P1, e as operações administrativas em P3. Nenhuma rota abaixo está exposta como tool neste PR. [Manual do Emissor Público para municípios, §1.1][sefin-restrita]

| Método e caminho documentado | Operação |
| --- | --- |
| `GET /parametrizacao/{codigoMunicipio}/convenio` | Convênio |
| `GET /parametrizacao/{codigoMunicipio}/{codigoServico}/{competencia}/aliquota` | Alíquota por competência |
| `GET /parametrizacao/{codigoMunicipio}/{codigoServico}/historicoaliquotas` | Histórico de alíquotas |
| `GET /parametrizacao/{codigoMunicipio}/{numeroBeneficio}/{competencia}/beneficio` | Benefício municipal |
| `POST /parametrizacao/{codigoMunicipio}/beneficiomunicipal/{idManut}` | Manutenção de benefício |
| `GET /parametrizacao/{codigoMunicipio}/{codigoServico}/{competencia}/regimes_especiais` | Regimes especiais |
| `POST /parametrizacao/{codigoMunicipio}/regimes_especiais/{idManut}` | Manutenção de regimes especiais |
| `GET /parametrizacao/{codigoMunicipio}/{competencia}/retencoes` | Retenções |
| `POST /parametrizacao/{codigoMunicipio}/retencoes/{idManut}` | Manutenção de retenções |
| `GET /parametrizacao/{codigoMunicipio}/{competencia}/retencoes/excecoes` | Exceções de retenção |
| `POST /parametrizacao/{codigoMunicipio}/{competencia}/retencoes/excecoes/{idManut}` | Manutenção das exceções |
| `GET /parametrizacao/{codigoMunicipio}/{competencia}/servicos` | Lista códigos nacional e municipal de serviços |

## Consulta sem certificado entregue

`consultar_adesao_nfse(municipio, uf)` lê a cópia local dos campos públicos `UF`, `NomeMunicipio`, `StatusConvenioSEFIN`, `AderenteAmbienteNacional` e `AderenteEmissorNacional` da [planilha oficial de 24/11/2026][planilha]. A ferramenta informa a data e a fonte. A falta de correspondência significa ausência na planilha para o nome e a UF informados. A adesão histórica ajuda a triagem e a escolha do emissor. Para decidir emitir hoje, confirme os parâmetros atuais do município, o acesso do contribuinte e o código de serviço aplicável à competência. A [Consulta Pública nacional][consulta-publica] continua disponível para uso no navegador.

A cópia inclui os cinco campos acima, ordenados por UF e nome, a partir da aba `sheet1` da planilha. São 5.571 registros únicos por UF e nome. SHA-256 do arquivo original: `eee8a3b86a4acca0740a6097356854bf142d5cd47a7ad39e2fa04b50bb1f2da1`. Para atualizar o CSV, baixe a versão vinculada pelo [monitoramento oficial][adesoes], confira os nomes das colunas e a unicidade dos registros, e atualize o arquivo, a data, a URL, o hash e os casos de teste juntos.

## Estrutura para certificado digital

O módulo `mcp_fiscal_brasil.nfse.autenticado` prepara a consulta local por chave de 50 dígitos nos endereços 1.01 anunciados para Sefin e ADN, com escolha explícita entre produção e produção restrita. O chamador cria um `ssl.SSLContext` com `ssl.create_default_context()` e carrega o certificado e a chave do titular autorizado com `SSLContext.load_cert_chain()`. Passe o contexto à função `consultar_nfse_por_chave_autenticada`. O cliente exige validação do servidor, restringe os destinos a bases oficiais fixas, desativa redirecionamentos e ignora proxies configurados no ambiente. Trate erros HTTP localmente sem registrar chaves ou respostas fiscais. [Catálogo de APIs][apis] · [Formato da chave][chave] · [Certificados cliente no HTTPX][httpx]

A consulta autenticada fica restrita ao Python local. O MCP público segue sem entrada para certificado ou chave privada. A seleção de leiaute 1.02 é recusada até validar servidor, prefixo, rota e respostas no contrato autorizado. A homologação da consulta exige certificado de contribuinte autorizado e chave de uma nota de teste desse perfil. Os testes locais simulam a resposta da API.

## Ordem de entrega do piloto e de adoção

| Prioridade | Ferramentas ou etapa | Critério para integrar |
| --- | --- | --- |
| P0 · entregue | Consulta pública de adesão e fonte datada | Distinguir convênio, ADN e Emissor Público Nacional para escolher o caminho de integração |
| P1 · piloto | Consultar os parâmetros vigentes de convênio e serviço. Implementar emissão pela Sefin em homologação e consulta autenticada da nota pela chave | Conferir os quatro contratos. Selecionar município e emissor de homologação, confirmar os dados do tomador e vincular a chave da nota ao pedido e à cobrança |
| P2 · conciliação | Consultar existência por `HEAD`, recuperar chave por DPS com autorização, consultar eventos e obter DANFSe | Se a emissão tiver resposta inconclusiva, recuperar a nota antes de considerar reenvio. Verificar o acesso de cada perfil |
| P3 · expansão | Distribuição por NSU, compartilhamento municipal, registros de eventos e manutenção de parâmetros | Definir papéis, escopos e trilha de auditoria. Validar assinatura, autorização e repetição segura em homologação |

Para o piloto alinhado com Pedro, o fluxo começa em Pix confirmado. Antes da aprovação humana, valide a autenticidade do webhook, concilie cobrança, conta e valor, trate reentregas sem duplicar e verifique os dados fiscais do tomador cadastrado. Pagador e tomador podem ser pessoas diferentes. Divergência ou falta de dado obrigatório vai para revisão. Após a aprovação, emita em homologação e confira a nota pela chave. Use DPS para recuperar resultados inconclusivos. Para o teste ponta a ponta ainda faltam liberação da API de teste da PushinPay, contrato e exemplo de webhook pago, simulação de Pix, município e emissor habilitados e acesso autenticado do contribuinte em produção restrita. Os controles da PushinPay pertencem à implementação do piloto.

[anuncio]: https://www.gov.br/nfse/pt-br/noticias/releases-1-2-e-3-em-producao
[cronograma]: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/atualizacoes-e-implantacoes/cronograma-das-releases-da-nota-tecnica-009
[rtc]: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/rtc
[apis]: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/apis-prod-restrita-e-producao
[producao]: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/documentacao-atual
[restrita]: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/producao-restrita
[sefin-legado]: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/documentacao-atual/manual-contribuintes-emissor-publico-api-snnfse-v1.0-20250317.pdf
[sefin-restrita]: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/producao-restrita/prod-res-manual-municipios-emissor-publico-api-snnfse-v1-2-20261123.pdf
[adn-legado]: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/documentacao-atual/manual-municipios-api-adn-snnfse-v2.0-20251125.pdf
[adn-restrita]: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/producao-restrita/prod-res-manual-municipios-apis-adn-snnfse-v2-1-20261123.pdf
[adn-contribuinte]: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/documentacao-atual/manual-municipios-apis-adn-sistema-nacional-nfs-e-v1-1-20261103.pdf
[consulta-publica]: https://www.nfse.gov.br/consultapublica
[adesoes]: https://www.gov.br/nfse/pt-br/municipios/monitoramento-adesoes
[planilha]: https://www.gov.br/nfse/pt-br/municipios/monitoramento-adesoes/municipios-aderentes-20261124.xlsx
[chave]: https://www.gov.br/nfse/pt-br/perguntas-frequentes/teste-do-perguntas
[httpx]: https://www.python-httpx.org/advanced/ssl/#client-side-certificates
