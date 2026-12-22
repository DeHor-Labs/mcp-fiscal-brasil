# Modulo NFe

Notas Fiscais Eletronicas: consulta, validação de chave, parse de XML.

## Tools MCP

- `consultar_nfe(chave_acesso)` - dados da NFe pela chave de 44 digitos
- `validar_chave_nfe(chave_acesso)` - validação do DV (módulo 11)
- `consultar_status_sefaz(uf)` - status do webservice SEFAZ por UF (exige certificado A1 desde a 0.6.0)

## Parser XML

```python
from mcp_fiscal_brasil.nfe.xml_parser import parse_nfe_xml

with open("nota.xml", "rb") as f:
    nfe = parse_nfe_xml(f.read(), chave="")
print(nfe.emitente.razao_social)
print(nfe.totais.valor_nota)
```

Na NF-e (modelo 55) e na NFC-e (modelo 65), `totais.valor_nota_com_tributos_reforma`
traz o valor de `total/vNFTot` quando informado no XML. `totais.valor_nota`
continua refletindo `total/ICMSTot/vNF`. O parser offline lê os valores declarados.
A [NT 2025.002-RTC v1.61, regras W60-05 e W60-10][nt-rtc] prevê essas
validações da SEFAZ em homologação em 29/03/2027 e em produção em 26/04/2027.

[nt-rtc]: https://www.nfe.fazenda.gov.br/PORTAL/exibirArquivo.aspx?AspxAutoDetectCookieSupport=1&conteudo=YtdheW9Fohk%3D#page=91

## Tool agentic

Para validação consolidada (XML + chave + emissor), use [`validate_nfe_full`](../agentic/nfe.md).

## Compatibilidade

- Layout: NFe 4.00 (atual desde 2018)
- Namespaces: `http://www.portalfiscal.inf.br/nfe` (com fallback para sem namespace)
- Mensagens SEFAZ: padrao nacional + Portal Nacional NFe

## Reforma Tributária do Consumo

O [Ato Conjunto RFB/CGIBS nº 12/2026](https://www.cgibs.gov.br/upload/arquivos/202612/14071000-ato-conjunto-rfb-cgibs-12-09-12-dou-958751507-0-1.pdf), publicado em 14/12/2026, trata de emissão e eventos da NF-e no Capítulo II, da NFC-e no Capítulo III e da NFS-e no Capítulo IV. Para prazos de cancelamento, confira a transição do art. 208. Esse artigo faz produzir efeitos em 01/01/2028 para os prazos específicos que enumera, incluindo os de NF-e, NFC-e e NFS-e.

O [Ato Conjunto RFB/CGIBS nº 15/2026](https://www.cgibs.gov.br/upload/arquivos/202612/16081724-ato-conjunto-rfb-cgibs-15-14-12-dou.pdf), publicado em edição extra do DOU em 15/12/2026 e disponibilizado no site do CGIBS em 16/12/2026, disciplina o recolhimento de IBS e CBS para os períodos de apuração de janeiro a outubro de 2027. Consulte os arts. 2º a 4º para os prazos e as condições aplicáveis ao saldo a recolher e ao saldo estimado. Pelo art. 6º, se a data prevista não for dia útil, antecipe o pagamento para o dia útil imediatamente anterior. O art. 7º exclui os débitos sobre a importação de bens materiais. As ferramentas deste módulo consultam e analisam documentos. O recolhimento segue o calendário do ato.
