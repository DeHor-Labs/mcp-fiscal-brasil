"""Recortes sintéticos do leiaute NF-e PL 010g v1.03. Não são notas assinadas."""

import pytest

from mcp_fiscal_brasil.nfe.xml_parser import parse_nfe_xml

CHAVE = "35240112345678000195550010000001231000000012"


@pytest.mark.parametrize("namespace", ["", 'xmlns="http://www.portalfiscal.inf.br/nfe"'])
def test_reforma_grupos_oficiais(namespace: str) -> None:
    xml = f"""<NFe {namespace}><infNFe><det nItem="1"><prod/><imposto>
    <IBSCBS><CST>000</CST><cClassTrib>000001</cClassTrib><gIBSCBS>
      <vBC>1000.00</vBC>
      <gIBSUF><pIBSUF>0.0500</pIBSUF><vIBSUF>0.50</vIBSUF></gIBSUF>
      <gIBSMun><pIBSMun>0.0500</pIBSMun><vIBSMun>0.50</vIBSMun></gIBSMun>
      <vIBS>1.00</vIBS><gCBS><pCBS>8.7000</pCBS><vCBS>87.00</vCBS></gCBS>
    </gIBSCBS></IBSCBS></imposto></det>
    <total><ISTot><vIS>0.00</vIS></ISTot><IBSCBSTot>
      <vBCIBSCBS>1000.00</vBCIBSCBS>
      <gIBS><gIBSUF><vIBSUF>0.50</vIBSUF></gIBSUF>
      <gIBSMun><vIBSMun>0.50</vIBSMun></gIBSMun><vIBS>1.00</vIBS></gIBS>
      <gCBS><vCBS>87.00</vCBS></gCBS>
    </IBSCBSTot></total></infNFe></NFe>"""
    nota = parse_nfe_xml(xml, CHAVE)
    item = nota.itens[0]
    assert item.aliquota_ibs_uf == item.aliquota_ibs_mun == 0.05
    assert item.aliquota_cbs == 8.7
    total = nota.totais_reforma
    assert total is not None
    assert item.valor_ibs_uf == total.valor_ibs_uf == 0.5
    assert item.valor_ibs_mun == total.valor_ibs_mun == 0.5
    assert total.valor_ibs == 1.0
    assert item.valor_cbs == total.valor_cbs == 87
    assert total.valor_is == 0


def test_is_sem_ibs() -> None:
    xml = "<NFe><infNFe><total><ISTot><vIS>7.50</vIS></ISTot></total></infNFe></NFe>"
    total = parse_nfe_xml(xml, CHAVE).totais_reforma
    assert total is not None and total.valor_is == 7.5
    assert total.valor_ibs is None
