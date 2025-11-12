from __future__ import annotations

from typing import Any, Dict, List, Tuple

from .base_model import BaseModel


class PedidoModel(BaseModel):
    @property
    def table_name(self) -> str:
        return "pedidos"

    @property
    def primary_key(self) -> str:
        return "id_pedido"

    @property
    def columns(self) -> Tuple[str, ...]:
        return ("data_pedido", "id_cliente", "status")

    def get_with_cliente(self) -> List[Dict[str, Any]]:
        query = (
            "SELECT p.*, c.nome AS nome_cliente, c.email "
            "FROM pedidos p "
            "JOIN cliente c ON p.id_cliente = c.id_cliente"
        )
        return self._query(query)

    def get_total_por_cliente(self) -> List[Dict[str, Any]]:
        query = (
            "SELECT c.nome, c.email, SUM(i.quantidade * i.preco_unitario) AS total_vendas "
            "FROM pedidos p "
            "JOIN cliente c ON p.id_cliente = c.id_cliente "
            "JOIN itens_pedido i ON p.id_pedido = i.id_pedido "
            "GROUP BY c.id_cliente"
        )
        return self._query(query)
