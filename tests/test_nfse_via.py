"""Testes da leitura offline da NFS-e Via (pedágio) e da manifestação do adquirente.

Todos os documentos são fictícios. Leiaute: Anexo IV v1.00.05 do Portal da NFS-e.
"""

import pytest
from fastmcp import Client

from mcp_fiscal_brasil._core.errors import FiscalError
from mcp_fiscal_brasil.nfse.via import (
    calcular_dv_chave_via,
    parse_nfse_via_xml,
)
from mcp_fiscal_brasil.shared.exceptions import XMLParseError

_CNPJ = "11222333000181"
_BASE_CHAVE = "1234567" + "1" + _CNPJ + "0000000000042" + "001" + "2701" + "7654321"


def _chave(base: str = _BASE_CHAVE) -> str:
    return base + calcular_dv_chave_via(base)


def _nota(
    chave: str | None = None, *, ns: str = "", ibscbs: bool = True, v_serv: str = "10.00"
) -> str:
    grupo = (
        "<ibscbs><CST>000</CST><cClassTrib>000002</cClassTrib><cindOp>080101</cindOp>"
        "<vBC>9.50</vBC><vLiq>9.50</vLiq><vTotNF>10.34</vTotNF>"
        "<gIBS><vIBSTot>0.01</vIBSTot><uf><pAliqEfetUF>0.05</pAliqEfetUF><vIBSUF>0.00</vIBSUF></uf>"
        "<mun><pAliqEfetMun>0.05</pAliqEfetMun><vIBSMun>0.01</vIBSMun></mun></gIBS>"
        "<gCBS><pAliq>8.70</pAliq><vCBS>0.83</vCBS></gCBS></ibscbs>"
        if ibscbs
        else ""
    )
    return f"""<NFSeVia versao="1.00"{ns}><infNFSeVia Id="VIA{chave or _chave()}">
      <tpAmb>2</tpAmb><cStat>100</cStat>
      <dhEmi>2027-01-10T10:00:00-03:00</dhEmi><dhCompet>2027-01-10T09:58:00-03:00</dhCompet>
      <fornec><CNPJ>{_CNPJ}</CNPJ><xNome>Concessionaria Ficticia</xNome><cMun>5208707</cMun></fornec>
      <cPracaEmi>7654321</cPracaEmi><xPracaEmi>Praca Teste</xPracaEmi>
      <cLocEmi>5208707</cLocEmi>
      <nNFSeVia>42</nNFSeVia><serie>001</serie>
      <serv><cLocOper>1234567</cLocOper><xLocOper>Trecho Teste</xLocOper><cTribNac>220101</cTribNac>
        <explVia><categVeic>01</categVeic><placa>TST0A00</placa></explVia></serv>
      <valores><vServ>{v_serv}</vServ><modPagamento>4</modPagamento>
        <trib><issqn><vBC>10.00</vBC><pAliq>5.00</pAliq><vISSQN>0.50</vISSQN></issqn>{grupo}</trib>
      </valores></infNFSeVia></NFSeVia>"""


def _evento(
    codigo: str = "203202",
    extra: str = "",
    *,
    documento: str = "11222333000181",
    tipo: str = "2",
    sequencia: str = "001",
) -> str:
    chave = _chave()
    return f"""<evento versao="1.00"><infEvento id="EVT{chave}{codigo}{sequencia}">
      <nSeqEvento>{sequencia}</nSeqEvento><chNFSeVia>{chave}</chNFSeVia>
      <dhEvento>2027-01-11T08:00:00-03:00</dhEvento><tpAmb>2</tpAmb>
      <e{codigo}><xDesc>Manifestacao</xDesc><tpNi>{tipo}</tpNi><CNPJCPF>{documento}</CNPJCPF>
      <xRazaoSocial>Frota Ficticia</xRazaoSocial>{extra}</e{codigo}>
    </infEvento></evento>"""


class TestDigitoVerificador:
    def test_calcula_o_modulo_11_com_pesos_de_2_a_9(self) -> None:
        # 1 na última posição: peso 2, soma 2, DV = 11 - 2.
        assert calcular_dv_chave_via("0" * 48 + "1") == "9"

    def test_resto_zero_ou_um_devolve_zero(self) -> None:
        assert calcular_dv_chave_via("0" * 49) == "0"
        # 6 na última posição: soma 12, resto 1.
        assert calcular_dv_chave_via("0" * 48 + "6") == "0"

    def test_letra_vale_ascii_menos_48(self) -> None:
        # A = 17, peso 2, soma 34, resto 1.
        assert calcular_dv_chave_via("0" * 48 + "A") == "0"
        # B = 18, peso 2, soma 36, resto 3, DV 8.
        assert calcular_dv_chave_via("0" * 48 + "B") == "8"

    @pytest.mark.parametrize("base", ["", "1" * 48, "1" * 50, "a" * 49, "-" * 49])
    def test_recusa_base_fora_do_formato(self, base: str) -> None:
        with pytest.raises(FiscalError):
            calcular_dv_chave_via(base)


class TestNota:
    def test_le_chave_partes_e_valores(self) -> None:
        nota = parse_nfse_via_xml(_nota())

        assert nota.tipo_documento == "nota"
        assert nota.chave_acesso == _chave()
        assert nota.chave_valida is True
        assert nota.nota is not None
        assert nota.nota.fornecedor_cnpj == _CNPJ
        assert nota.nota.placa == "TST0A00"
        assert nota.nota.municipio_praca == "5208707"
        assert nota.assinatura_presente is False
        assert nota.nota.valor_servico == 10.0
        assert nota.nota.valor_issqn == 0.5
        assert nota.nota.valor_ibs_total == 0.01
        assert nota.nota.valor_cbs == 0.83
        assert nota.nota.valor_total_com_ibs_cbs == 10.34
        assert nota.avisos == []

    def test_aceita_namespace(self) -> None:
        nota = parse_nfse_via_xml(_nota(ns=' xmlns="http://exemplo.invalid/via"'))

        assert nota.nota is not None and nota.nota.valor_servico == 10.0

    def test_grupo_ibscbs_ausente_fica_nulo_e_nao_zero(self) -> None:
        nota = parse_nfse_via_xml(_nota(ibscbs=False))

        assert nota.nota is not None
        assert nota.nota.valor_cbs is None
        assert nota.nota.valor_ibs_total is None

    def test_digito_errado_marca_chave_invalida(self) -> None:
        certa = _chave()
        errada = certa[:-1] + str((int(certa[-1]) + 1) % 10)

        nota = parse_nfse_via_xml(_nota(errada))

        assert nota.chave_valida is False
        assert any("dígito verificador" in aviso for aviso in nota.avisos)

    def test_avisa_quando_o_cnpj_da_chave_difere_do_fornecedor(self) -> None:
        base = _BASE_CHAVE.replace(_CNPJ, "99999999000191")

        nota = parse_nfse_via_xml(_nota(_chave(base)))

        assert any("CNPJ" in aviso for aviso in nota.avisos)

    def test_valor_ilegivel_gera_aviso(self) -> None:
        nota = parse_nfse_via_xml(_nota(v_serv="10,00"))

        assert nota.nota is not None and nota.nota.valor_servico is None
        assert any("vServ" in aviso for aviso in nota.avisos)

    @pytest.mark.parametrize("valor", ["NaN", "Infinity", "", "123456789012345678.99"])
    def test_valor_fora_do_formato_gera_aviso(self, valor: str) -> None:
        nota = parse_nfse_via_xml(_nota(v_serv=valor))

        assert nota.nota is not None and nota.nota.valor_servico is None
        assert any("vServ" in aviso for aviso in nota.avisos)

    def test_le_a_chave_substituida(self) -> None:
        subst = f"<subst><chSubstda>{_chave()}</chSubstda></subst><fornec>"

        nota = parse_nfse_via_xml(_nota().replace("<fornec>", subst))

        assert nota.nota is not None and nota.nota.chave_substituida == _chave()

    @pytest.mark.parametrize(
        ("assinatura", "esperado"),
        [
            ("<Signature/>", False),
            ("<Signature><SignatureValue>YWJj</SignatureValue></Signature>", True),
        ],
    )
    def test_assinatura_exige_valor_preenchido(self, assinatura: str, esperado: bool) -> None:
        nota = parse_nfse_via_xml(_nota().replace("</NFSeVia>", f"{assinatura}</NFSeVia>"))

        assert nota.assinatura_presente is esperado

    @pytest.mark.parametrize("em_bytes", [True, False])
    def test_preserva_acentos_com_declaracao_latin1(self, em_bytes: bool) -> None:
        xml = '<?xml version="1.0" encoding="ISO-8859-1"?>' + _nota().replace(
            "Concessionaria", "Concessionária"
        )

        nota = parse_nfse_via_xml(xml.encode("iso-8859-1") if em_bytes else xml)

        assert nota.nota is not None
        assert nota.nota.fornecedor_nome == "Concessionária Ficticia"

    def test_avisa_quando_ha_mais_de_um_documento(self) -> None:
        nota = parse_nfse_via_xml(f"<lote>{_nota()}{_nota()}</lote>")

        assert any("2 documentos" in aviso for aviso in nota.avisos)


class TestManifestacao:
    def test_le_o_aceite(self) -> None:
        doc = parse_nfse_via_xml(_evento())

        assert doc.tipo_documento == "manifestacao"
        assert doc.chave_acesso == _chave()
        assert doc.manifestacao is not None
        assert doc.manifestacao.codigo_evento == "203202"
        assert doc.manifestacao.resultado == "aceite"
        assert doc.manifestacao.adquirente_documento == "11222333000181"
        assert doc.avisos == []

    def test_mascara_o_cpf_do_adquirente(self) -> None:
        doc = parse_nfse_via_xml(_evento(documento="12345678909", tipo="1"))

        assert doc.manifestacao is not None
        assert doc.manifestacao.adquirente_documento == "***.456.789-**"
        assert "12345678909" not in doc.model_dump_json()

    @pytest.mark.parametrize("documento", ["CPF12345678909", "123456789091"])
    def test_oculta_documento_fora_do_formato(self, documento: str) -> None:
        doc = parse_nfse_via_xml(_evento(documento=documento, tipo="2"))

        assert doc.manifestacao is not None
        assert doc.manifestacao.adquirente_documento == "***"

    @pytest.mark.parametrize(
        "cpf", ["12345678909", "123.456.789-09", "123 456 789 09", "123 . 456 . 789 - 09"]
    )
    def test_oculta_cpf_em_texto_livre(self, cpf: str) -> None:
        extra = f"<cMotivo>99</cMotivo><xMotivoRejeita>CPF {cpf} vendeu o veiculo</xMotivoRejeita>"
        xml = _evento("203204", extra).replace("Frota Ficticia", f"Joao {cpf}")

        doc = parse_nfse_via_xml(xml)

        assert doc.manifestacao is not None
        assert doc.manifestacao.justificativa == "CPF *** vendeu o veiculo"
        assert doc.manifestacao.adquirente_nome == "Joao ***"

    def test_avisa_quando_o_aceite_traz_motivo_de_rejeicao(self) -> None:
        doc = parse_nfse_via_xml(_evento(extra="<cMotivo>3</cMotivo>"))

        assert doc.manifestacao is not None and doc.manifestacao.descricao_motivo is None
        assert any("aceite" in aviso for aviso in doc.avisos)

    def test_le_a_rejeicao_com_a_descricao_do_motivo(self) -> None:
        doc = parse_nfse_via_xml(_evento("203204", "<cMotivo>2</cMotivo>"))

        assert doc.manifestacao is not None
        assert doc.manifestacao.resultado == "rejeicao"
        assert doc.manifestacao.codigo_motivo == "2"
        assert doc.manifestacao.descricao_motivo == "Não ocorrência da passagem do veículo"
        assert doc.avisos == []

    @pytest.mark.parametrize(
        ("extra", "trecho"),
        [
            ("<cMotivo>99</cMotivo>", "xMotivoRejeita"),
            ("<cMotivo>1</cMotivo><xMotivoRejeita>texto de teste longo</xMotivoRejeita>", "1186"),
            ("<cMotivo>9</cMotivo>", "cMotivo"),
            ("", "cMotivo"),
        ],
    )
    def test_avisa_sobre_motivo_inconsistente(self, extra: str, trecho: str) -> None:
        doc = parse_nfse_via_xml(_evento("203204", extra))

        assert any(trecho in aviso for aviso in doc.avisos)

    def test_motivo_99_com_justificativa_nao_gera_aviso(self) -> None:
        extra = (
            "<cMotivo>99</cMotivo><xMotivoRejeita>Veiculo vendido antes da data</xMotivoRejeita>"
        )

        doc = parse_nfse_via_xml(_evento("203204", extra))

        assert doc.avisos == []
        assert doc.manifestacao is not None
        assert doc.manifestacao.justificativa == "Veiculo vendido antes da data"

    def test_avisa_sequencia_diferente_de_001(self) -> None:
        doc = parse_nfse_via_xml(_evento(sequencia="002"))

        assert any("1191" in aviso for aviso in doc.avisos)

    def test_avisa_quando_o_identificador_difere_do_evento(self) -> None:
        doc = parse_nfse_via_xml(_evento().replace('id="EVT', 'id="EVX'))

        assert any("identificador" in aviso for aviso in doc.avisos)

    def test_oculta_documento_de_tipo_cpf_com_tamanho_errado(self) -> None:
        doc = parse_nfse_via_xml(_evento(documento="1234567890", tipo="1"))

        assert doc.manifestacao is not None
        assert doc.manifestacao.adquirente_documento == "***"

    def test_recusa_aceite_e_rejeicao_juntos(self) -> None:
        xml = _evento().replace(
            "</infEvento>", "<e203204><cMotivo>1</cMotivo></e203204></infEvento>"
        )

        with pytest.raises(FiscalError, match="mutuamente"):
            parse_nfse_via_xml(xml)


class TestEntradaInvalida:
    @pytest.mark.parametrize(
        "xml",
        [
            "<NFe><infNFe/></NFe>",
            "<NFSeVia/>",
            '<NFSeVia><infNFSeVia Id="VIA123"/></NFSeVia>',
            "<evento><infEvento><e101101/></infEvento></evento>",
        ],
    )
    def test_levanta_erro_do_projeto(self, xml: str) -> None:
        with pytest.raises(FiscalError):
            parse_nfse_via_xml(xml)

    @pytest.mark.parametrize("xml", ["", "<NFSeVia>"])
    def test_xml_malformado_levanta_erro_de_leitura(self, xml: str) -> None:
        with pytest.raises(XMLParseError):
            parse_nfse_via_xml(xml)

    @pytest.mark.parametrize("entidade", ['SYSTEM "file:///etc/hosts"', '"Praca Y"'])
    def test_recusa_dtd_em_vez_de_perder_o_campo(self, entidade: str) -> None:
        xml = f"<!DOCTYPE x [<!ENTITY e {entidade}>]>" + _nota().replace("Praca Teste", "&e;")

        with pytest.raises(FiscalError, match="DTD"):
            parse_nfse_via_xml(xml)

    def test_recusa_evento_nao_suportado_com_chave_valida(self) -> None:
        with pytest.raises(FiscalError, match="Evento não suportado"):
            parse_nfse_via_xml(_evento("101101"))

    @pytest.mark.parametrize("em_bytes", [True, False])
    def test_limite_inclui_a_declaracao_xml(self, em_bytes: bool) -> None:
        xml = f'<?xml version="1.0"{" " * (1024 * 1024)}?>' + _nota()

        with pytest.raises(FiscalError, match="1 MB"):
            parse_nfse_via_xml(xml.encode() if em_bytes else xml)

    def test_recusa_xml_acima_do_limite(self) -> None:
        xml = _nota().replace("Praca Teste", "x" * (1024 * 1024))

        with pytest.raises(FiscalError, match="1 MB"):
            parse_nfse_via_xml(xml)


async def test_ferramenta_mcp_le_a_nota() -> None:
    from mcp_fiscal_brasil.server import app

    async with Client(app) as cliente:
        resposta = await cliente.call_tool("parse_nfse_via_xml", {"xml_content": _nota()})

    dados = resposta.structured_content
    assert dados is not None
    assert dados["chave_valida"] is True
    assert dados["nota"]["valor_cbs"] == 0.83
    assert dados["manifestacao"] is None


async def test_descricao_informa_os_dados_que_saem_visiveis() -> None:
    from mcp_fiscal_brasil.server import app

    async with Client(app) as cliente:
        ferramentas = await cliente.list_tools()

    descricao = next(f.description for f in ferramentas if f.name == "parse_nfse_via_xml")
    assert descricao is not None
    assert "nome do adquirente e a placa do veículo saem visíveis" in descricao
