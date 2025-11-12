from __future__ import annotations

from typing import Any, Dict, List, Tuple

from .base_model import BaseModel


class PagamentoModel(BaseModel):
    @property
    def table_name(self) -> str:
        return "pagamento"

    @property
    def primary_key(self) -> str:
        return "id_pagamento"

    @property
    def columns(self) -> Tuple[str, ...]:
        return (
            "id_pedido",
            "valor_pago",
            "forma_pagamento",
            "data_pagamento",
            "status_pagamento",
        )

    def get_total_por_forma(self) -> List[Dict[str, Any]]:
        query = (
            "SELECT forma_pagamento, SUM(valor_pago) AS total_pago "
            "FROM pagamento "
            "GROUP BY forma_pagamento"
        )
        return self._query(query)

    def get_with_pedido(self) -> List[Dict[str, Any]]:
        query = (
            "SELECT pg.*, p.data_pedido, c.nome AS nome_cliente "
            "FROM pagamento pg "
            "JOIN pedidos p ON pg.id_pedido = p.id_pedido "
            "JOIN cliente c ON p.id_cliente = c.id_cliente"
        )
        return self._query(query)
