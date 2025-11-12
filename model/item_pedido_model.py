from __future__ import annotations

from typing import Any, Dict, List, Tuple

from .base_model import BaseModel


class ItemPedidoModel(BaseModel):
    @property
    def table_name(self) -> str:
        return "itens_pedido"

    @property
    def primary_key(self) -> str:
        return "id_item"

    @property
    def columns(self) -> Tuple[str, ...]:
        return ("id_pedido", "id_produto", "quantidade", "preco_unitario")

    def get_by_pedido(self, pedido_id: int) -> List[Dict[str, Any]]:
        query = (
            "SELECT i.*, p.nome_produto "
            "FROM itens_pedido i "
            "JOIN produto p ON i.id_produto = p.id_produto "
            "WHERE i.id_pedido = ?"
        )
        return self._query(query, (pedido_id,))

    def get_produtos_mais_vendidos(self) -> List[Dict[str, Any]]:
        query = (
            "SELECT p.nome_produto, SUM(i.quantidade) AS total_vendido, "
            "SUM(i.quantidade * i.preco_unitario) AS total_receita "
            "FROM itens_pedido i "
            "JOIN produto p ON i.id_produto = p.id_produto "
            "GROUP BY p.id_produto "
            "ORDER BY total_vendido DESC"
        )
        return self._query(query)

    def get_totais_por_pedido(self) -> Dict[int, Dict[str, float]]:
        query = (
            "SELECT id_pedido, "
            "SUM(quantidade) AS total_itens, "
            "SUM(quantidade * preco_unitario) AS total_valor "
            "FROM itens_pedido GROUP BY id_pedido"
        )
        resultados = self._query(query)
        return {
            linha["id_pedido"]: {
                "total_itens": float(linha.get("total_itens", 0)) if linha.get("total_itens") is not None else 0.0,
                "total_valor": float(linha.get("total_valor", 0.0)) if linha.get("total_valor") is not None else 0.0,
            }
            for linha in resultados
        }
