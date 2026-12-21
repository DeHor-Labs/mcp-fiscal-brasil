# Modulo NFe

Notas Fiscais Eletronicas: consulta, validação de chave, parse de XML.

## Tools MCP

- `consultar_nfe(chave_acesso)` - dados da NFe pela chave de 44 digitos
- `validar_chave_nfe(chave_acesso)` - validação do DV (módulo 11)
- `consultar_status_sefaz(uf)` - status do webservice SEFAZ por UF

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
