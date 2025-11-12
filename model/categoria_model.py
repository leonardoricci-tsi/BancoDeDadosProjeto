from __future__ import annotations

from typing import Tuple

from .base_model import BaseModel


class CategoriaModel(BaseModel):
    @property
    def table_name(self) -> str:
        return "categoria"

    @property
    def primary_key(self) -> str:
        return "id_categoria"

    @property
    def columns(self) -> Tuple[str, ...]:
        return ("nome_categoria",)
