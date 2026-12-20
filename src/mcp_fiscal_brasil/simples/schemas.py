from datetime import date

from pydantic import BaseModel, Field


class SimplesStatus(BaseModel):
    cnpj: str
    simples_nacional: bool | None
    data_opcao: date | None = None
    data_exclusao: date | None = None
    mei: bool | None
    data_opcao_mei: date | None = None
    data_exclusao_mei: date | None = None
    consulta_bem_sucedida: bool = Field(default=True, exclude=True)
    fonte_confirmada: bool = True
    """Indica se a fonte confirmou ambas as opções. Um valor nulo é desconhecido."""
