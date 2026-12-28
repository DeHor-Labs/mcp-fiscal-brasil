# NFS-e Nacional: cobertura da NT 009

O Portal da NFS-e confirmou a entrada das releases 1, 2 e 3 em produção em 08/12/2026, por volta das 20h. A Sefin Nacional v2 e o ADN v2 aceitam exclusivamente o leiaute 1.02 da NT 009. Os endereços anteriores continuam atendendo ao leiaute 1.01 (NT 004 e NT 007) durante a transição, com data de desligamento a divulgar. O cronograma confirma a implantação do Emissor Web dos subitens 99.02 a 99.05 em 23/12/2026. Na atualização de 24/12/2026, a Release 4 (evoluções do Simples Nacional) figura em desenvolvimento. [Comunicado de produção][anuncio] · [Cronograma][cronograma] · [Documentação da RTC][rtc]

Na atualização de 24/12/2026, o catálogo de produção passou a listar o [manual do Emissor Público para municípios v1.3, §1.6][sefin-municipios-producao], o [manual do ADN para municípios v3.0, §1.7][adn-municipios-producao] e o [manual do ADN para contribuintes v1.2, §1.3][adn-contribuinte]. Os três indicam os endereços dos Swaggers de produção 1.01 e 1.02. O [guia do Emissor Web v1.5, §4.4][emissor-web-novas-operacoes] documenta a emissão para as novas operações. A validação das APIs continua dependendo de acesso aos Swaggers ou do contrato OpenAPI oficial.

## Acesso aos quatro contratos de produção

| Serviço | Leiaute | Swagger oficial | Verificação de 09/12/2026 |
| --- | --- | --- | --- |
| Sefin Nacional | 1.01 | [Legado](https://sefin.nfse.gov.br/SefinNacional/docs/index) | HTTP 403 sem certificado cliente |
| Sefin Nacional | 1.02 | [v2](https://sefin.nfse.gov.br/v2/docs/index) | HTTP 403 sem certificado cliente |
| ADN | 1.01 | [Legado](https://adn.nfse.gov.br/docs/index.html) | TLS recusou cliente sem certificado |
| ADN | 1.02 | [v2](https://adn.nfse.gov.br/v2/docs/index.html) | TLS recusou cliente sem certificado |

### Busca pública e limites da verificação

| Fonte | Resultado em 09/12/2026 |
| --- | --- |
| Swagger e JSON em produção | Tentativas sob `/SefinNacional` e `/v2` na Sefin, e na raiz e sob `/v2` no ADN. Também foram testados `swagger/v1/swagger.json`, `swagger/v2/swagger.json`, `swagger.json`, `docs/swagger.json`, `swagger/docs/v1` e `docs/v1`. A Sefin retornou HTTP 403 e o ADN recusou a conexão TLS sem certificado. |
| Swagger e JSON em produção restrita | O [catálogo oficial][apis] aponta `/API/SefinNacional/docs/index` e `/docs/index.html` para os dois serviços. A Sefin retornou HTTP 403 sob `/API/SefinNacional` e `/SefinNacional`. Os caminhos candidatos `/v2` e `/API/v2` da Sefin retornaram HTTP 404. O ADN recusou TLS na raiz e em `/v2`. Os mesmos sufixos de JSON foram testados. |
| Portal NFS-e e NT 009 | O Portal publica manuais, Anexo I (DPS e NFS-e), Anexo II (pedidos e eventos) e os pacotes XSD de 08/12. Os ZIPs oficiais 1.02 baixados de [produção][producao] e [produção restrita][restrita] são idênticos, com SHA-256 `1674752917cda3f7d7ba318c4550e2dd9a1c5af93009680f24f42616db4529e3`. Os dez arquivos XSD coincidem byte a byte com a [cópia pública versionada][xsd-publico]. O XSD confirma o leiaute XML. |
| Repositórios públicos | O [nfse-php][espelho-legado] arquiva contratos v1 da Sefin, recepção ADN e serviços por perfil. O [open-nfse][espelho-restrito] preserva cópias históricas de produção restrita. Os espelhos consultados não trazem os contratos dos endpoints de produção v2. |

O inventário abaixo cruza os manuais oficiais com as cópias históricas dos contratos v1. A lista integral e a composição atual dos quatro Swaggers de produção continuam **não verificadas**. Em particular, o catálogo confirma os endereços dos Swaggers v2, enquanto as bases de execução, os métodos, os esquemas HTTP e a autenticação por operação aguardam os JSON oficiais. O Portal classifica os manuais de produção como comuns aos dois ambientes.

## Operações documentadas e cobertura do MCP

Os caminhos são relativos e seguem a grafia documental, com espaços de edição removidos. A coluna v2 indica a evidência documental e o estado de verificação do Swagger de produção. **P1** é o primeiro grupo de novas ferramentas autenticadas, **P2** é o grupo de conciliação e **P3** reúne operações administrativas. As prioridades detalhadas vêm abaixo.

### Sefin Nacional

| Método e caminho documentado | Legado 1.01 | v2 (produção) | MCP e prioridade |
| --- | --- | --- | --- |
| `GET /DANFSe` | Aviso de mudança do serviço na cópia v1. A API DANFSe do ADN v1.0 foi desativada | Swagger v2 **não verificado** | Sem tool. [Registro oficial][danfse-suspenso] |
| `GET /ParametrosMunicipais` | Aviso de mudança do serviço na cópia v1. O catálogo aponta o ADN de parametrização | Swagger v2 **não verificado** | Sem tool para o aviso. [Catálogo oficial][apis] |
| `POST /decisao-judicial/nfse` | Consta na cópia v1 e no manual especializado | O Portal lista o manual como comum aos dois ambientes. Swagger v2 **não verificado** | Sem tool. P3, fora do piloto. [Manual oficial, §1.1.2][decisao] |
| `POST /nfse` | Gera a NFS-e a partir da DPS | Emissão anunciada para v2. Método e caminho no Swagger **não verificados** | Sem tool. P1 no piloto, com DPS validada e aprovação humana |
| `GET /nfse/{chaveAcesso}` | Consulta por chave no manual e na cópia v1 | Manual de homologação descreve a consulta. Swagger v2 **não verificado** | Cliente Python local 1.01 com mTLS. P1 no MCP autenticado |
| `GET /dps/{id}` | Recupera a chave para ator autorizado | Swagger v2 **não verificado** | Sem tool. P2 para recuperação após resposta inconclusiva |
| `HEAD /dps/{id}` | Indica existência com certificado válido | Swagger v2 **não verificado** | Sem tool. P2 para consultar existência sem recuperar a chave |
| `POST /nfse/{chaveAcesso}/eventos` | Registra evento | Swagger v2 **não verificado** | Sem tool. P3 com assinatura, perfis e aprovação |
| `GET /nfse/{chaveAcesso}/eventos` | Manual lista o método. Ausente da cópia v1 | Swagger v2 **não verificado** | Sem tool. P2 |
| `GET /nfse/{chaveAcesso}/eventos/{tipoEvento}` | Manual lista o método. Ausente da cópia v1 | Swagger v2 **não verificado** | Sem tool. P2 |
| `GET /nfse/{chaveAcesso}/eventos/{tipoEvento}/{numSeqEvento}` | Recupera evento específico | Swagger v2 **não verificado** | Sem tool. P2 |
| `GET /parametros_municipais/{codigoMunicipio}/convenio` | Consulta de convênio | Swagger v2 **não verificado**. Manual de homologação remete ao ADN | Sem tool da API. A consulta pública usa a planilha de adesão |
| `GET /parametros_municipais/{codigoMunicipio}/{codigoServico}` | Parâmetros de serviço | Swagger v2 **não verificado**. Manual de homologação descreve consultas distintas no ADN | Sem tool. P1 para pré-validação fiscal |
| `GET /parametros_municipais/{codigoMunicipio}/{CPF/CNPJ}` | O manual repete o padrão para retenções e benefícios. Distinguir operações depende do Swagger | Swagger v2 **não verificado**. Manual de homologação descreve consultas distintas no ADN | Sem tool. P3 |

Fontes: [Manual do Emissor Público para contribuintes, §§1.1–1.4][sefin-legado] · [Manual do Emissor Público para municípios em homologação, §§1.1–1.4][sefin-restrita] · [Comunicado de produção][anuncio].

### ADN

O manual para municípios e o guia de distribuição para contribuintes descrevem perfis distintos. O catálogo publica também [Swagger para municípios](https://adn.nfse.gov.br/municipios/docs/index.html) e [Swagger para contribuintes](https://adn.nfse.gov.br/contribuintes/docs/index.html). As linhas desses manuais ajudam a mapear as operações conhecidas, com composição atual dos Swaggers raiz 1.01 e v2 **não verificada**. [Catálogo de APIs][apis]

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
| `GET /DFe/PrimeiroNSU/{data}` | Manual municipal de homologação §1.4.2 e [manual de produção do ADN para contribuintes, §1.1, item c][adn-contribuinte]. A data é a de geração do NSU para distribuição e pode diferir da data de emissão da nota. Swagger por versão e perfil ainda pendente de verificação | Sem tool. P3 |
| `GET /danfse/{chaveAcesso}` | Rota histórica para PDF. O Portal registra desativação da API DANFSe do ADN v1.0 em 03/08/2026. [Registro oficial][danfse-suspenso] | Sem tool. Para PDF automatizado, avaliar geração local a partir do XML autorizado |
| `GET /NFSe/{ChaveAcesso}/Eventos` | Distribuição para contribuintes. A grafia e o perfil são os do guia, sem fundir a linha com a interface municipal | Sem tool. P2 |

Fontes: [Manual do ADN para municípios, produção, §§1.1–1.5][adn-legado] · [Manual do ADN para municípios, homologação, §§1.1–1.5][adn-restrita] · [Manual do ADN para contribuintes, §1.1][adn-contribuinte].

As cópias v1 do ADN distinguem a recepção municipal (`POST /DFe` com prefixo declarado `/adn`), a distribuição municipal e a distribuição do contribuinte (ambas com `GET /DFe/{NSU}` e `GET /NFSe/{ChaveAcesso}/Eventos`). O manual municipal documenta também consultas por chave, DPS, eventos e distribuição por último NSU. A cópia da recepção confirma a operação de lote desse perfil. A composição integral e o prefixo atual do Swagger raiz permanecem **não verificados**. [Cópias públicas v1][espelho-legado] · [Manual municipal][adn-legado] · [Guia de contribuintes][adn-contribuinte]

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

A consulta autenticada fica restrita ao Python local. O MCP público segue sem entrada para certificado ou chave privada. A seleção de leiaute 1.02 é recusada até validar servidor, prefixo, rota e respostas no contrato autorizado. A NT 009 também muda a formação da chave: o trecho de nove dígitos do código aleatório passa a conter a série da DPS e quatro posições que admitem letras e números. A consulta v2 deve validar a chave segundo o leiaute 1.02. [NT 009 v1.02, §2.17][nt009-chave] A homologação da consulta exige certificado de contribuinte autorizado e chave de uma nota de teste desse perfil. Os testes locais simulam a resposta da API.

## Ordem de entrega do piloto e de adoção

| Prioridade | Ferramentas ou etapa | Critério para integrar |
| --- | --- | --- |
| P0 · entregue | Consulta pública de adesão e fonte datada | Distinguir convênio, ADN e Emissor Público Nacional para escolher o caminho de integração |
| P1 · piloto | Consultar os parâmetros vigentes de convênio e serviço. Implementar emissão pela Sefin em homologação e consulta autenticada da nota pela chave | Conferir os quatro contratos. Selecionar município e emissor de homologação, confirmar os dados do tomador e vincular a chave da nota ao pedido e à cobrança |
| P2 · conciliação | Consultar existência por `HEAD`, recuperar chave por DPS com autorização, consultar eventos e avaliar geração local de DANFSe quando houver demanda | Se a emissão tiver resposta inconclusiva, recuperar a nota antes de considerar reenvio. Verificar o acesso de cada perfil |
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
[adn-contribuinte]: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/documentacao-atual/manual-contribuintes-api-adn-snnfse-v1-2-20261209.pdf
[sefin-municipios-producao]: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/documentacao-atual/manual-municipios-emissor-publico-api-adn-snnfs-e-v1-3-20261214.pdf
[adn-municipios-producao]: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/documentacao-atual/manual-municipios-api-adn-snnfse-v3-0-20261214.pdf
[emissor-web-novas-operacoes]: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/documentacao-atual/guia-emissor-publico-nacional-web-snnfse-ern-v1-5-20261209-1.pdf
[consulta-publica]: https://www.nfse.gov.br/consultapublica
[adesoes]: https://www.gov.br/nfse/pt-br/municipios/monitoramento-adesoes
[planilha]: https://www.gov.br/nfse/pt-br/municipios/monitoramento-adesoes/municipios-aderentes-20261124.xlsx
[chave]: https://www.gov.br/nfse/pt-br/perguntas-frequentes/teste-do-perguntas
[httpx]: https://www.python-httpx.org/advanced/ssl/#client-side-certificates
[espelho-legado]: https://github.com/nfse-nacional/nfse-php/tree/4befe4d6a2b4adca9503875f93da71428d944fc9/references/api-specs
[espelho-restrito]: https://github.com/fm-s/open-nfse/tree/15675a23a6ef68cbf41ae272b9d211f38049e978/specs
[xsd-publico]: https://github.com/fm-s/open-nfse/tree/15675a23a6ef68cbf41ae272b9d211f38049e978/schemas/1.02-nt009
[decisao]: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/documentacao-atual/manual-contribuintes-emissor-publico-api-emissao-decisao-administrativa-judicial-v1.0-20260126.pdf#page=3
[danfse-suspenso]: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/atualizacoes-e-implantacoes?ambiente=producao&data=2026-08-03
[nt009-chave]: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/rtc/nt-009-se-cgnfse-v1-02.pdf#page=23
