from __future__ import annotations

import sqlite3
from typing import Any, Dict, List, Tuple

try:
    from ..model.pagamento_model import PagamentoModel
    from ..model.pedido_model import PedidoModel
except (ImportError, ValueError):
    from model.pagamento_model import PagamentoModel
    from model.pedido_model import PedidoModel


class PagamentoController:
    def __init__(self) -> None:
        self.model = PagamentoModel()
        self.pedido_model = PedidoModel()

    def listar(self) -> List[Dict[str, Any]]:
        return self.model.get_with_pedido()

    def criar(self, dados: Dict[str, Any]) -> Tuple[bool, str]:
        if not self.pedido_model.get_by_id(dados.get("id_pedido")):
            return False, "Pedido informado não existe."
        try:
            self.model.create(dados)
            return True, "Pagamento registrado."
        except sqlite3.IntegrityError as exc:
            mensagem = str(exc)
            if "pagamento.id_pedido" in mensagem:
                return False, "Este pedido já possui um pagamento registrado."
            return False, "Dados duplicados para o pagamento."
        except Exception as exc:
            return False, f"Erro ao registrar pagamento: {exc}"

    def atualizar(self, pagamento_id: int, dados: Dict[str, Any]) -> Tuple[bool, str]:
        try:
            self.model.update(pagamento_id, dados)
            return True, "Pagamento atualizado."
        except sqlite3.IntegrityError as exc:
            mensagem = str(exc)
            if "pagamento.id_pedido" in mensagem:
                return False, "Este pedido já possui um pagamento registrado."
            return False, "Dados duplicados para o pagamento."
        except Exception as exc:
            return False, f"Erro ao atualizar pagamento: {exc}"

    def excluir(self, pagamento_id: int) -> Tuple[bool, str]:
        try:
            self.model.delete(pagamento_id)
            return True, "Pagamento removido."
        except Exception as exc:
            return False, f"Erro ao remover pagamento: {exc}"

    def relatorio_total_por_forma(self) -> List[Dict[str, Any]]:
        return self.model.get_total_por_forma()
