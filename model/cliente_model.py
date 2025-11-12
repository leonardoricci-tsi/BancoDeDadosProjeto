from __future__ import annotations

from typing import Tuple

from .base_model import BaseModel


class ClienteModel(BaseModel):
    @property
    def table_name(self) -> str:
        return "cliente"

    @property
    def primary_key(self) -> str:
        return "id_cliente"

    @property
    def columns(self) -> Tuple[str, ...]:
        return ("nome", "email", "cpf", "telefone", "endereco", "data_cadastro")
