# Changelog

## [0.7.1](https://github.com/DeHor-Labs/mcp-fiscal-brasil/compare/v0.7.0...v0.7.1) (2026-12-30)


### Correções

* corrige a transição do PIS e da Cofins na importação ([#240](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/240)) ([b5ab3cd](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/b5ab3cd2c2f853375f42fafe9deb301b37608fdf))


### Documentação

* atualiza a contagem para 47 ferramentas ([#239](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/239)) ([ee1e750](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/ee1e75067237f15ef211bead32e1180bf19c4d72))
* atualiza os manuais de produção da NT 009 ([#237](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/237)) ([c5ffadc](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/c5ffadc32b450d237740a110b0f46ca2511449a8))
* esclarece a transição de CBS e IBS no início de 2027 ([#241](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/241)) ([7510099](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/7510099e44f874422533ea28f589552042d970b9))

## [0.7.0](https://github.com/DeHor-Labs/mcp-fiscal-brasil/compare/v0.6.0...v0.7.0) (2026-12-28)


### Novas funcionalidades

* lê o XML da NFS-e Via e da manifestação do adquirente ([#232](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/232)) ([76dee95](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/76dee95adcbbf8c2f836dc06306817715c4502f5))


### Correções

* corrige CBS e IBS de 2027 no simulador ([#236](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/236)) ([8206ef7](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/8206ef751086bc57c66e11c55bb50e33f501f1dc))


### Documentação

* atualiza marcos da RTC e alíquota da CBS para 2027 ([#235](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/235)) ([b6c26a8](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/b6c26a8ba7639f19333be7ec8663d86bbf3200fd))
* explica a manifestação do adquirente na NFS-e Via ([#230](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/230)) ([8d7ec00](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/8d7ec003a2c55b88e5a8a7a229c372118887cf74))
* informa os dados visíveis na leitura da NFS-e Via ([#233](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/233)) ([026ecd1](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/026ecd165e83ed4527ee87a6882f9109f52905d3))

## [0.6.0](https://github.com/DeHor-Labs/mcp-fiscal-brasil/compare/v0.5.1...v0.6.0) (2026-12-22)


### ⚠ BREAKING CHANGES

* Python 3.10 deixa de ser suportado; a versão mínima passa a ser a 3.11. Além disso, `consultar_status_sefaz` passa a exigir certificado digital A1 (`NFE_CERTIFICADO_PATH` e `NFE_CERTIFICADO_SENHA`), porque consulta o webservice real da SEFAZ.

### Novas funcionalidades

* **cnpj,nfe:** provedor premium opcional cpfcnpj.com.br (opt-in) ([#142](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/142)) ([10a3890](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/10a38904e157718e3fcd37afc166de132817487b))
* **nfse:** documentar NT 009 e consultar adesão municipal ([#215](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/215)) ([dec2307](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/dec2307addc7fe12fd2c0b943f4efb45e4cdd297))


### Correções

* CLI sem traceback e status do Simples sem falso erro para CNPJ não optante ([#139](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/139)) ([46ae8f2](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/46ae8f2b4a87a0cd52243e061c36f439d818be18))
* corrige ferramentas que liam endpoints de objeto como lista ([#107](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/107)) ([d055004](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/d055004f89bb0bea2505b212d39e156d624a83d1))
* corrige vulnerabilidades de dependências (auditoria supply chain) ([#130](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/130)) ([6bccf21](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/6bccf2123a734392953928cffb8fd05fdc877a98))
* **deps:** atualiza mcp para 1.30 (GHSA-84m7-p3x7-pcfv) ([#162](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/162)) ([e36c234](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/e36c23411631a669d721db72ad1f713907b0edbb))
* **importacao:** avisa que PIS/COFINS-Importação valem até 31/12/2026 ([#228](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/228)) ([f197dfd](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/f197dfd6b60e61e3777de6b1cadc1e3a1a0c0522))
* **nfe:** expõe total da nota com tributos da reforma ([#224](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/224)) ([50bdae7](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/50bdae7b34538c9dc43c37216c17664b9de5c0f3))
* **nfe:** vincular assinatura ao infNFe e limitar leitura do certificado ([#124](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/124)) ([bba0a9f](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/bba0a9f896969940ab2f49a171fc75ea592401e4))
* reimplementa consulta de status SEFAZ e porta correcoes do fork Italo9 ([#116](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/116)) ([34b648a](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/34b648ac2da35fdda288c1bda94438da3a767615))
* **rtc:** detalha IBS e CBS de 2027 e 2028 ([#223](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/223)) ([b288744](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/b288744d4deb4b3fdf911ff820c4af6b5b4b8601))


### Melhorias de desempenho

* **cli:** reduz a inicialização na validação offline de CPF ([#219](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/219)) ([6739317](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/673931778ced09801a8aaf67899baeeb76a47dda))


### Documentação

* acentuar negativas no comparativo ([#123](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/123)) ([e78917a](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/e78917a7f6845b9f1b6701a61d20856ecf5fb5c8))
* adiciona badge de cobertura de testes (85%) ao README ([#108](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/108)) ([fc2a086](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/fc2a086475de3f8059104594b61d79e3d31ec9ea))
* adiciona landing page ([#161](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/161)) ([99bab13](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/99bab13b7414ecafb3c86bdc08e22d1d7fdda84c))
* adiciona link da LinkedIn Newsletter no README ([#105](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/105)) ([ce614b6](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/ce614b652171f73c62b5acb711795a2e6c5814d0))
* adiciona link do site e corrige contagem de ferramentas para 45 ([#163](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/163)) ([9cee1f4](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/9cee1f4212acc6fed3289830ef271fd8779ebe9b))
* alinha comandos de contribuição com CI ([#111](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/111)) ([21b46a4](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/21b46a4d737de96f05512b05808984aa56e01c2e))
* atualiza roadmap para o estado real (v0.5.x) e Star History responsivo a tema ([#106](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/106)) ([b0d3a74](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/b0d3a74e0255e2f8a145815ff533ac27fd95b9c7))
* corrige acentos no README do wrapper npm ([#112](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/112)) ([9fbb1eb](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/9fbb1ebea47a45c7cf7966a67a972d3745e7670c))
* corrige ancora de workflows no README ([#110](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/110)) ([6fbae4e](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/6fbae4e90b02b47f575719ce049627f2f2dd4d71))
* guia de integração fiscal para 2027 ([#216](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/216)) ([7ee6445](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/7ee64457b3f44ebcf8c91d6a0e5bd2b8f9109885))
* limpa cabeçalho do README (oculta mcp-name + corrige badge de downloads) ([#103](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/103)) ([7f2981f](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/7f2981f5354cb0fe1ed315cdf0bc03a25e1c46e9))
* prepara os textos da versão 0.6.0 ([#229](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/229)) ([ae645d9](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/ae645d96990aa8778223b835e7d9cae3d6b9dd4a))
* publica checklist verificável do MCP Fiscal ([#138](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/138)) ([c0ec426](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/c0ec42609e9bb477c3f6f1fdae844d5f2ee9a2ce))
* referencia atos da reforma tributária de dezembro ([#222](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/222)) ([efdebba](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/efdebbaf8c45906522252faf90df7e95cac570ef))
* registra a NT 008 v1.03 do DANFSe ([#221](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/221)) ([104e3c6](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/104e3c6a2ef85851af1416f63b6597df4675cd6b))
* **rtc:** registra NFS-e Digi e Imposto Seletivo ([#226](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/226)) ([256fb1b](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/256fb1be0266d33fad99fde9274449d1946a9981))


### Integração contínua

* adiciona auditoria permanente de supply chain (osv-scanner + dependabot) ([df13676](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/df136768d8936fb7522f70fae38894d7234abd6a))
* publica no registry MCP a partir do release-please ([#164](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/164)) ([903d4b1](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/903d4b15e8ae9a6f3516d6d75cd2a14c8d1686ab))

## 0.6.0 - detalhes e migração

Correções originadas do fork de Italo9 (github.com/Italo9/mcp-fiscal-brasil),
portadas seletivamente para o repositório canônico.

### Ajustes de conformidade com a documentação do provedor cpfcnpj.com.br

* timeout dedicado `CPFCNPJ_TIMEOUT` (padrão 60s, recomendado pela documentação),
  usado só nas consultas ao provedor premium, sem alterar o timeout global das
  fontes gratuitas
* rate limit por pacote: NF-e/NFC-e por chave (100/102) usam um limitador próprio
  de 2 req/s por conta (HTTP 429 + erroCodigo 1007), separado do de 20 req/s dos
  demais pacotes (CPF/CNPJ/IE)
* token do provedor mascarado na origem: o primeiro segmento do path (onde viaja o
  token) é substituído por `***` nas URLs carregadas pelos erros de transporte,
  apenas para o cliente do provedor premium (fontes gratuitas intactas)

### BREAKING CHANGES

* Python 3.10 deixa de ser suportado: a versão mínima passa a ser a 3.11. Em
  Python 3.10, o instalador mantém a 0.5.1
* `consultar_status_sefaz` agora consulta o webservice real da SEFAZ
  (NfeStatusServico4, mTLS) em vez do proxy da BrasilAPI, e por isso passa a
  exigir certificado digital A1 configurado (`NFE_CERTIFICADO_PATH` /
  `NFE_CERTIFICADO_SENHA`). Sem certificado, a tool levanta
  `FiscalConfigurationError`; o endpoint REST `GET /v1/nfe/status-sefaz`
  responde 503 em vez de fingir sucesso com lista vazia.

### Novas funcionalidades

* tool `consultar_cpf` (premium, opt-in via `CPFCNPJ_TOKEN`) consulta a situação
  cadastral do CPF na Receita Federal para conferir destinatário de NF-e/NFC-e ou
  tomador de NFS-e (pessoa física) antes de emitir; deriva `apto_emissao` (verdadeiro
  só quando Regular), valida o dígito verificador antes de gastar crédito, mascara o
  CPF em todo log e não expõe campos operacionais do provedor. Pacote configurável por
  `CPFCNPJ_CPF_PACKET` (`26` padrão, `8`, `3` ou `1`). Exposta também no endpoint REST
  `POST /v1/cpf/cadastro` (CPF no corpo JSON, fora do path) e no SDK
  (`consultar_cpf` / `consultar_cpf_sync`)
* consulta real de status da SEFAZ via NfeStatusServico4 (mTLS), substituindo
  o antigo proxy da BrasilAPI que retornava 404 para toda UF
* endpoint `GET /v1/fiscal/certificado/status` informa apenas
  configurado/válido/validade_fim - sem titular nem CNPJ, para não permitir
  reconhecimento de identidade em um endpoint sem autenticação - sem nunca
  expor o arquivo ou a senha do certificado
* endpoint `GET /v1/nfe/status-sefaz` consolidado, consultando as 27 UFs em
  paralelo quando nenhuma UF específica é informada, com cache em memória de
  60 segundos por UF para conter o fan-out de chamadas mTLS reais ao
  certificado do operador; falha pontual de rede em uma UF é omitida da
  resposta (sem derrubar a chamada inteira), mas certificado ausente responde
  503 e não mais lista vazia
* `POST /v1/nfe/validate` aceita conteúdo XML inline (campo `xml`), além do
  `xml_path` (caminho de arquivo) já existente
* configuração de certificado digital A1 via `NFE_CERTIFICADO_PATH`,
  `NFE_CERTIFICADO_SENHA`, `NFE_EMITENTE_CNPJ` e `NFE_AMBIENTE`; quando
  `NFE_EMITENTE_CNPJ` está definido, todo certificado carregado é conferido
  contra esse CNPJ
* nova exceção `FiscalConfigurationError` para integrações fiscais que
  exigem configuração ausente no deploy (distinta de erro de validação de
  input ou de falha do serviço externo)

### Correções

* healthcheck do Dockerfile passa a detectar automaticamente o modo do
  container (stdio vs. REST API vs. MCP HTTP/SSE), evitando falso "unhealthy"
  permanente; o servidor MCP passa a expor `GET /health` nos transportes
  http/sse (antes só existia `/mcp`, então o healthcheck sempre falhava
  nesses modos)
* `GET /v1/nfe/status-sefaz` não engole mais `FiscalConfigurationError` como
  sucesso vazio (200); certificado ausente agora responde 503 com detail
  claro. Degradação silenciosa (log + omissão da UF) fica restrita a falha
  pontual de rede (`FiscalHTTPError`)
* `GET /v1/fiscal/certificado/status` deixa de expor titular e CNPJ do
  certificado configurado (recon desnecessário em endpoint sem autenticação)

### Refatoração

* helpers de carregamento de certificado A1 e envio SOAP com mTLS
  (`carregar_pkcs12`, `criar_ssl_context_em_memoria`, `enviar_soap`)
  extraídos para `nfe/_soap_mtls.py` e compartilhados entre distribuição,
  manifestação e consulta de status
* `_endpoint_para_uf` (status_sefaz.py) passa a levantar
  `FiscalValidationError` para UF sem endpoint mapeado, em vez de
  `FiscalConfigurationError` (reservada a certificado A1 ausente)

### Notas

* Follow-up conhecido (pré-existente ao port, fora de escopo desta entrega):
  as rotas REST deste serviço não possuem autenticação nem rate limit por
  cliente. Avaliar API key e/ou rate limit por cliente em versão futura.

### Correções (CLI e Simples Nacional, 2026-09-03)

* CLI `simples` não vaza mais traceback: CNPJ válido sem opção pelo Simples/MEI (BrasilAPI responde 404) agora retorna status negativo em vez de erro; CNPJ com dígito verificador inválido de fato continua sendo rejeitado antes de qualquer chamada de rede
* nenhum subcomando do CLI (`cnpj`, `cpf`, `cep`, `simples`, `municipio`, `compliance`, `supplier`, `regimes`) vaza mais traceback: erro de negócio vira JSON estruturado no stdout com código de saída 1, erro inesperado com código 2
* corpo de resposta HTTP não-JSON de serviços externos agora vira `FiscalHTTPError` em vez de `json.JSONDecodeError` não tratado

## [0.5.1](https://github.com/DeHor-Labs/mcp-fiscal-brasil/compare/v0.5.0...v0.5.1) (2026-06-21)


### Documentação

* polimento das notas de release em pt-BR ([#101](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/101)) ([c26e4d9](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/c26e4d95a779dcb19ebb0938ac10ae6b89e6ad45))


### Integração contínua

* sincroniza metadados JSON no Release Please

## [0.5.0](https://github.com/DeHor-Labs/mcp-fiscal-brasil/compare/v0.4.0...v0.5.0) (2026-06-21)


### Novas funcionalidades

* cálculo de impostos de importação por NCM (MVP) ([#70](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/70)) ([85916e2](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/85916e23f41149d8f02d8bca3d8dead3a4df2fc2))
* circuit breaker para a NFS-e Nacional ADN ([#49](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/49)) ([#68](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/68)) ([2fa2f52](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/2fa2f52a4783eb79d12a076efb1b46f75a8fd3fc))


### Correções

* endurece a validação fiscal e os metadados de release ([#99](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/99)) ([93ec232](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/93ec2327404f04991cee035845f9d176264d8e4b))
* parser SPED extrai valores de PIS/COFINS/ICMS ([#61](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/61)) ([#67](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/67)) ([6078b7b](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/6078b7b66c79879cda24bf8ffe9e3cde89ea315c))
* render do README no PyPI (imagem com URL absoluta + número de tools) ([#80](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/80)) ([db2fd31](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/db2fd310e841076a85c5d9ac4e9a8763adce87c1))
* valida caminhos de arquivo contra path injection (CodeQL High) ([#81](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/81)) ([be6f39e](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/be6f39e25aaa9680f7d88f32cfc67138d5988a11))
* welcome bot em pt-BR e sem comentar em bots ([#82](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/82)) ([8a47c4d](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/8a47c4de6293def59b17070c7d4f0914771e2cc3))


### Documentação

* corrige indentação da docstring de SPED ([#100](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/100)) ([42734bb](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/42734bb16e4b578c5ee8670837d4ad63eb59f8b4))
* seção Como acompanhar (Discussions, releases, newsletter) ([#75](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/75)) ([18366f7](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/18366f7acd82f25fa4b2bceb401dfe8e24fd9104))


### Integração contínua

* adiciona workflow CodeQL com `workflow_dispatch` para reverificação manual ([bc96ed5](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/bc96ed5bc2701079127737fcdf5c5398c916ba81))
* auto-aprovar e auto-mergear Dependabot patch/minor (vulnerabilidades inclusas) ([#83](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/83)) ([c852707](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/c852707d3cd14157924600a058da2670d4f6cc7d))
* bots de triagem de issues (on-open + re-triagem semanal) ([#69](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/69)) ([51263b5](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/51263b5266b2846df3f74d725ea10d1f55e8f510))
* CodeQL focado em segurança (security-extended) ([#85](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/85)) ([72ebaf6](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/72ebaf60f800d0cbc3bc39abbf72efc5f61f506a))
* fixa actions por SHA (cadeia de suprimentos, CodeQL) ([#86](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/86)) ([fce7066](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/fce70663c90976d1b15d2c50027cfc537118e847))
* release automatizado com release-please (Release PR + publish encadeado) ([#87](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/87)) ([1875227](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/18752278f4bd153743ff0ee32e733cf28acfbb63))
* release notes automáticas com release-drafter (motor de newsletter via GitHub) ([#79](https://github.com/DeHor-Labs/mcp-fiscal-brasil/issues/79)) ([26a3dda](https://github.com/DeHor-Labs/mcp-fiscal-brasil/commit/26a3dda93578c888d76a6fd6f70fdef3c015ec4c))

## [Unreleased]

### Added

#### Cálculo de tributos de importação por NCM (módulo `importacao`)

- `calcular_tributos_importacao` - calcula a cascata completa de tributos de importação
  (II, IPI, PIS/COFINS-importação, ICMS grossed-up, AFRMM e taxa Siscomex) a partir do
  valor aduaneiro, alíquota II (TEC) informada pelo usuário, UF importadora e modal.
  Offline para IPI (banco NCM/TIPI), ICMS (tabela interna de alíquotas estaduais),
  AFRMM e Siscomex. Retorna breakdown por tributo com base, alíquota, valor, fundamento
  legal, avisos e disclaimers obrigatórios. Sem API key. Escopo MVP: fora de antidumping,
  regimes especiais, acordos bilaterais e alíquotas diferenciadas de PIS/COFINS.
- `consultar_aliquotas_importacao` - retorna a alíquota IPI do banco NCM/TIPI bundled,
  os defaults de PIS/COFINS-importação (2,1% e 9,65%, Lei 10.865/2004) e aviso sobre
  a alíquota II (TEC), que não está disponível offline e deve ser informada pelo usuário.
  Útil para conferir a alíquota IPI antes de usar calcular_tributos_importacao.

- Circuit breaker para o client da NFS-e Nacional (ADN): apos 5 falhas consecutivas,
  novas chamadas sao bloqueadas por 60 s sem tocar a API, evitando sobrecarga em
  instabilidades do servico. O estado e reset automaticamente apos o periodo de
  cooldown ou em caso de sucesso (#49).

### Fixed

- Parser SPED agora extrai corretamente os valores de PIS (M210 `VL_CONT_PER`),
  COFINS (M610 `VL_CONT_PER`) e ICMS (E110 `VL_ICMS_RECOLHER`) como valores a
  recolher do período, garantindo comparabilidade entre os três tributos (#61).

### Changed

- **BREAKING:** `summarize_sped` renomeia a chave `icms_total` de `metricas_chave`
  para duas chaves distintas, eliminando a inconsistência semântica entre bruto e
  líquido:
  - `icms_a_recolher` - `VL_ICMS_RECOLHER` (campo 13 do E110): valor líquido a
    recolher após créditos e deduções; comparável com `pis_total` e `cofins_total`.
  - `icms_total_debitos` - `VL_TOT_DEBITOS` (campo 02 do E110): total bruto de
    débitos por saídas/prestações; informativo, não deve ser somado aos demais para
    calcular carga fiscal total.

  Fonte: Guia Prático EFD ICMS/IPI, Ato COTEPE/ICMS 44/2018 (versão 018).

- **BREAKING:** `listar_registros_sped` retorna `campos` como `list[str]` (indexável
  por posição) em vez da string bruta com separadores `|`. Código que fazia
  `registro["campos"].split("|")` deve passar a usar `registro["campos"]` diretamente.

## [0.4.0] - 2026-06-20

Onda 2: modulo NF-e completo (parse, DANFE, assinatura, distribuicao, manifestacao) e
simulador da transicao tributaria IBS/CBS (Reforma Tributaria 2026-2033). Total de tools
sobe de 36 para 42.

### Added

#### Simulador da Reforma Tributaria IBS/CBS (modulo `agentic.reforma`)

- `simular_transicao_reforma_tributaria` - simula o impacto financeiro da transicao
  tributaria entre 2026 e 2033 para um produto dado. Recebe valor bruto, aliquota atual
  de PIS/COFINS/ISS/ICMS e CNAE, retorna tabela anual com aliquotas IBS/CBS por fase,
  carga tributaria comparada (atual vs. nova) e economia/custo estimado por ano.
  Sem API key, offline. Fonte: LC 214/2025 e Resolucao Comite Gestor CG-IBS n. 1/2025.

#### Normalizacao auxiliar (modulo `agentic.reforma`)

- Helpers internos `normalizar_aliquota_atual` e `normalizar_regime` para canonicalizacao
  de inputs antes do calculo - garantem que entradas em percentual (ex: 12 vs 0.12) e
  strings de regime (simples, lucro_presumido, lucro_real) sejam tratadas uniformemente.

#### Parse e DANFE offline (modulo `nfe`)

- `parse_nfe_xml` - parseia XML bruto de NF-e ou NFC-e e retorna dados estruturados
  (emitente, destinatario, itens, totais, protocolo). Sem API key, offline.
- `gerar_danfe` - gera DANFE PDF (A4, modelo 55) a partir do XML. Retorna base64.
  Sem API key, offline. Requer namespace `http://www.portalfiscal.inf.br/nfe`.
  Modelo 65 (NFC-e) nao suportado na v1.0.0 da lib brazilfiscalreport.
- `validar_assinatura_nfe` - valida assinatura XMLDSig e extrai dados do certificado
  assinante (titular, CNPJ/CPF, validade, AC emissora). Sem API key, offline.
  Suporte opcional a CA bundle PEM para validar cadeia ICP-Brasil.

#### Distribuicao e manifestacao com certificado A1 (opt-in)

- `baixar_nfe_distribuicao` - baixa documentos via NFeDistribuicaoDFe (SEFAZ) usando
  certificado A1 local (.pfx/.p12). Suporta distNSU, consNSU e consChNFe.
  O certificado nunca e enviado a servidores externos - autenticacao mTLS local.
- `manifestar_nfe` - registra manifestacao do destinatario via NFeRecepcaoEvento.
  Eventos: 210200 (Ciencia), 210210 (Confirmacao), 210220 (Desconhecimento),
  210240 (Operacao nao Realizada). Assinatura XMLDSig feita localmente.

#### Novas dependencias

- `brazilfiscalreport==1.0.0` - geracao de DANFE PDF
- `signxml>=4.5.1` - validacao e assinatura XMLDSig
- `cryptography>=48.0.1` - manipulacao de certificados X.509 e PKCS12

### Security

- Toda entrada XML externa e validada via `parse_xml()` (lxml com
  `resolve_entities=False`, `no_network=True`) antes de ser entregue a
  brazilfiscalreport, que usa `xml.etree` sem protecao XXE propria.
- Senhas de certificados A1 nunca aparecem em logs, excecoes ou disco persistente.
- Arquivos PEM temporarios criados com permissao 0600 e removidos no bloco `finally`.

## [0.3.1] - 2026-06-18

### Fixed

- Corrige `mcp-name` no README para `io.github.DeHor-Labs/mcp-fiscal-brasil` (case correto da org no GitHub), necessario para validacao de ownership no registry oficial MCP.
- Corrige namespace no `server.json` para `io.github.DeHor-Labs/mcp-fiscal-brasil`.

## [0.3.0] - 2026-06-17

Onda 1: expansao de tabelas fiscais offline, indexadores do Banco Central e exposicao
de seis novos modulos no servidor MCP. Total de tools sobe de 20 para 36.

### Added

#### Tabelas fiscais offline (modulo `tabelas`)
- `consultar_ncm` - lookup de codigo NCM na TIPI (banco SQLite bundled, offline)
- `consultar_cfop` - descricao e natureza de operacao por codigo CFOP
- `validar_cst` - validacao de Codigo de Situacao Tributaria (CST/CSOSN)
- `consultar_cest` - consulta de codigo CEST por produto
- `consultar_aliquota_icms` - aliquota interestadual ICMS/DIFAL por par de UFs
- Script `scripts/build_tabelas_db.py` para popular o banco com a TIPI completa oficial

#### Indexadores BCB (modulo `bcb`)
- `taxa_selic` - taxa Selic vigente via SGS Banco Central
- `ipca_periodo` - acumulado IPCA em intervalo de datas via SGS
- `ptax_data` - cotacao PTAX de compra/venda em data especifica via OData BCB
- `calcular_correcao_monetaria` - correcao monetaria de valor entre duas datas pelo IPCA

#### Novos modulos expostos no servidor MCP
- `cep` - `consultar_cep` via BrasilAPI (ja existia no SDK, agora exposto como tool MCP)
- `cnae` - `consultar_cnae` e `buscar_cnae` via BrasilAPI/IBGE
- `ibge` - `consultar_municipios_ibge` e `consultar_estado_ibge` via IBGE Localidades
- `mei` - `consultar_status_mei` via BrasilAPI
- `empresa` - `consultar_empresa_completa` com dados CNPJ + Simples em paralelo

#### Descriptions Glama aplicadas em todas as 16 tools novas
- Padrao: Purpose, quando usar vs nao usar, comportamento offline/online, Parameter Semantics
- Tools existentes melhoradas: `listar_cnpjs_por_nome`, `analyze_cnpj_compliance`,
  `risk_score_supplier`, `consultar_empresas_lote`

#### Metadata para registries MCP (PR #51)
- `server.json` atualizado com description rica, tags completas e campo `_meta` no
  formato do registry oficial (io.modelcontextprotocol.registry/publisher-provided)
- `pyproject.toml` com keywords expandidos para melhor discoverability no PyPI:
  `brazil`, `icms`, `simples-nacional`, `ncm`, `cfop`, `tax`, `finance`, `government`
- `smithery.yaml` com cabecalho de pitch e descriptions mais claras
- README atualizado com tagline destacando 36 ferramentas e suporte a Reforma Tributaria 2026

#### Empacotamento
- Arquivos `*.db` das tabelas fiscais incluidos no wheel via `hatch.build.targets.wheel`

### Changed

- Total de tools MCP: **36** (era 20 antes da Onda 1)
- Cobertura de testes: **327 testes** passando (era ~117 na v0.2.2)

### Fixed

- Corrige inversão das alíquotas de ICMS interestadual (Resolução do Senado Federal
  n. 22/1989): operações com origem em Sul/Sudeste exceto ES (SP, RJ, MG, PR, RS, SC)
  para destinos N/NE/CO/ES retornam 7%, e as demais retornam 12%, conforme a norma.
  O bug afetava `consultar_aliquota_icms` e o cálculo de DIFAL. (#54)
- Workflow `welcome.yml`: inputs da `actions/first-interaction@v3` corrigidos de hifens
  (`repo-token`, `issue-message`, `pr-message`) para underscores (`repo_token`,
  `issue_message`, `pr_message`), que e o padrao exigido pela v3 da action

## [0.2.2] - 2026-06-08

Release de consolidação dos fluxos agenticos fiscais e da publicação do pacote.

### Added
- `consultar_empresas_lote` para triagem em lote de fornecedores com compliance, score e erros por CNPJ.
- Documentação de posicionamento, casos de uso e catálogo agentico v0.2.x.
- Cobertura de testes para validação de NFSe, sandbox de arquivos da API e path traversal relativo.

### Changed
- Repositório, docs e metadados migrados para `DeHor-Labs/mcp-fiscal-brasil`.
- Workflows do GitHub Actions atualizados para versões mais novas de `checkout`, `setup-python`, `cache`, `first-interaction` e `dependabot/fetch-metadata`.
- Exemplos de Docker e instalação atualizados para a versão `0.2.2`.

### Fixed
- Validação de CNPJ nos endpoints REST antes de chamar serviços externos.
- Restrição de caminhos de NFe/SPED a um diretório base configurável com permissão restritiva.
- Validação de entradas NFSe e padronização do campo `numero`.
- Processamento em lote com concorrência controlada, limite de lote e logs estruturados de falha.

## [0.2.1] - 2026-05-29

### Changed

- Ajuste de consistência de release metadata entre `pyproject.toml`, `server.json` e `npm-wrapper/package.json` (todos com versão `0.2.1`).
- Corrigida a documentação de histórico de releases para incluir uma entrada de `0.2.1` com foco em alinhamento de versionamento e integridade de artefatos.

## [0.2.0] - 2026-05-20

Release focada em produzir o MCP fiscal brasileiro mais completo do mercado.

### Added

#### Fase 1 - Infraestrutura comum (`_core/`)
- HTTP client unificado (`httpx` + `tenacity` retry exponencial + `cachetools` cache pluggable + `aiolimiter` rate-limit per-host)
- Logging estruturado JSON via `structlog`
- Configuracao via `pydantic-settings` com env vars `MCP_FISCAL_*`
- Hierarquia de exceptions tipadas

#### Fase 2 - 8 novas fontes de dados
- `cnae/` - tabela CNAE da Receita
- `cpf/` - validação algoritmica offline
- `simples/` - regime Simples Nacional
- `mei/` - status MEI
- `ibge/` - municipios, UFs, códigos IBGE
- `cep/` - lookup de endereço por CEP
- `empresa/` - dados consolidados de empresa
- `certidoes/` - geracao de URLs de certidoes (CND, FGTS, CNDT)

#### Fase 3 - Tools agenticas (`agentic/`)
- `analyze_cnpj_compliance` - relatório consolidado (CNPJ + Simples + MEI + CNAE) com score 0-100 e risco classificado
- `compare_tax_regimes` - comparativo MEI/Simples/Lucro Presumido/Lucro Real com alíquota efetiva e imposto estimado
- `risk_score_supplier` - due diligence de fornecedor com recomendação (aprovar/aprovar_com_ressalvas/investigar/recusar)
- `validate_nfe_full` - validação consolidada de NFe (parse XML + chave + situação do emissor)
- `summarize_sped` - sumário executivo de arquivo SPED

#### Fase 4 - Multiplas interfaces
- **CLI** (`mcp-fiscal`) - typer com comandos cnpj, cpf, cep, simples, municipio, compliance, supplier, regimes. Flag `--json`.
- **REST API** (`mcp-fiscal-api`) - FastAPI com endpoints `/v1/*` e OpenAPI docs em `/docs`
- **Web UI demo** - rota `/` da API com pagina htmx 2.0 (CNPJ lookup, compliance, comparativo de regimes)
- **npm wrapper** (`mcp-fiscal-brasil` no npm) - TypeScript que spawna o CLI Python para uso em apps Node.js

#### Fase 5 - Docker e release
- Dockerfile multi-stage com healthcheck e usuário não-root
- docker-compose com profiles para API e MCP HTTP
- Bump v0.1.1 -> v0.2.0

### Changed
- Author corrigido para "Nikolas de Hor" (era "Nikolas DeHor")
- Modulos legados (cnpj, nfe, sped) refatorados para usar `_core`
- Suite de testes expandida para **117 testes** (era ~70)

### Quality gates
- `mypy --strict`: limpo no código novo
- `ruff check` + `ruff format`: limpos
- Cobertura: 80%+ no código novo



### Added
- 8 modules: CNPJ, CPF, NFe, NFSe, Simples Nacional, SPED, eSocial, Certidoes
- 14 MCP tools for fiscal queries via natural language
- SDK mode: FiscalBrasil class for direct Python integration
- 5 integration examples: basic, FastAPI, Django, batch validation, ERP
- NFe fallback chain: BrasilAPI -> Portal Nacional -> partial key data
- eSocial catalog expanded to 45+ events (S-1.0 complete)
- NFSe coverage expanded to 50+ municipalities (all state capitals + major cities)
- CI/CD: GitHub Actions (lint, test, publish PyPI), Docker, pré-commit
- Published on PyPI: pip install mcp-fiscal-brasil

### Fixed
- XXE vulnerability in xml_utils.py (safe parser with resolve_entities=False)
- Chave NFe validator: weights and direction corrected (SEFAZ spec right-to-left)
- HTTP client: leading slash in paths breaking httpx URLs
- FastMCP: description -> instructions (breaking change v3.1.1)
- datetime.utcnow() deprecated -> datetime.now(timezone.utc)
- 28 ruff lint errors, 5 mypy errors corrected
- Portuguese text review across all 17 source files (~530 corrections)

## [0.1.0] - 2026-03-27

### Added
- Initial release
- Project structure with 41 Python files
- Shared module: HTTP client, rate limiter, validators, XML utils
- Basic tools for all 8 fiscal modules
