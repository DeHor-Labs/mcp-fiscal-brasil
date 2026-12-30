from pydantic import BaseModel, computed_field

from mcp_fiscal_brasil.cnpj.schemas import AtividadeCNAE
from mcp_fiscal_brasil.shared.schemas import Endereco


class EmpresaInfo(BaseModel):
    cnpj: str
    razao_social: str
    nome_fantasia: str | None = None
    situacao: str
    porte: str | None = None
    natureza_juridica: str | None = None
    simples_nacional: bool | None
    mei: bool | None
    atividade_principal: AtividadeCNAE | None = None
    atividades_secundarias: list[AtividadeCNAE] = []
    endereco: Endereco | None = None

    @computed_field
    def simples_confirmado(self) -> bool:
        """A fonte confirmou ambos os indicadores de opção tributária."""
        return self.simples_nacional is not None and self.mei is not None
