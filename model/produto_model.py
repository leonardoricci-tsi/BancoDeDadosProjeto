from __future__ import annotations

from typing import Any, Dict, List, Tuple

from .base_model import BaseModel


class ProdutoModel(BaseModel):
    @property
    def table_name(self) -> str:
        return "produto"

    @property
    def primary_key(self) -> str:
        return "id_produto"

    @property
    def columns(self) -> Tuple[str, ...]:
        return ("nome_produto", "descricao", "preco", "estoque", "id_categoria")

    def get_with_category(self) -> List[Dict[str, Any]]:
        query = (
            "SELECT p.*, c.nome_categoria "
            "FROM produto p "
            "JOIN categoria c ON p.id_categoria = c.id_categoria"
        )
        return self._query(query)

    def adjust_stock(self, produto_id: int, delta: int) -> None:
        query = "UPDATE produto SET estoque = estoque + ? WHERE id_produto = ?"
        self._execute(query, (delta, produto_id))

    def get_low_stock(self, limite: int) -> List[Dict[str, Any]]:
        query = "SELECT * FROM produto WHERE estoque <= ?"
        return self._query(query, (limite,))

    def exists_in_category(self, categoria_id: int) -> bool:
        query = "SELECT 1 FROM produto WHERE id_categoria = ? LIMIT 1"
        return bool(self._query(query, (categoria_id,)))

    def exists_by_name_and_category(self, nome_produto: str, categoria_id: int) -> bool:
        query = (
            "SELECT 1 FROM produto "
            "WHERE LOWER(nome_produto) = LOWER(?) AND id_categoria = ? "
            "LIMIT 1"
        )
        return bool(self._query(query, (nome_produto.strip(), categoria_id)))
