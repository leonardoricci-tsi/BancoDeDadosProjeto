from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

try:
    from ..model.item_pedido_model import ItemPedidoModel
    from ..model.pedido_model import PedidoModel
    from ..model.produto_model import ProdutoModel
except (ImportError, ValueError):
    from model.item_pedido_model import ItemPedidoModel
    from model.pedido_model import PedidoModel
    from model.produto_model import ProdutoModel


class PedidoController:
    def __init__(self) -> None:
        self.pedido_model = PedidoModel()
        self.item_model = ItemPedidoModel()
        self.produto_model = ProdutoModel()

    def listar(self) -> List[Dict[str, Any]]:
        return self.pedido_model.get_with_cliente()

    def listar_itens(self, pedido_id: int) -> List[Dict[str, Any]]:
        return self.item_model.get_by_pedido(pedido_id)

    def criar(self, dados: Dict[str, Any]) -> Tuple[bool, str, Optional[int]]:
        try:
            pedido_id = self.pedido_model.create(dados)
            return True, "Pedido criado com sucesso.", pedido_id
        except Exception as exc:
            return False, f"Erro ao criar pedido: {exc}", None

    def atualizar_status(self, pedido_id: int, status: str) -> Tuple[bool, str]:
        try:
            self.pedido_model.update(pedido_id, {"status": status})
            return True, "Status atualizado."
        except Exception as exc:
            return False, f"Erro ao atualizar status: {exc}"

    def excluir(self, pedido_id: int) -> Tuple[bool, str]:
        try:
            itens = self.listar_itens(pedido_id)
            for item in itens:
                self.produto_model.adjust_stock(item["id_produto"], item["quantidade"])
            self.pedido_model.delete(pedido_id)
            return True, "Pedido removido."
        except Exception as exc:
            return False, f"Erro ao remover pedido: {exc}"

    def adicionar_item(
        self,
        pedido_id: int,
        id_produto: int,
        quantidade: int,
        preco_unitario: Optional[float] = None,
    ) -> Tuple[bool, str]:
        produto = self.produto_model.get_by_id(id_produto)
        if not produto:
            return False, "Produto não encontrado."
        if quantidade <= 0:
            return False, "Quantidade deve ser maior que zero."
        if produto["estoque"] < quantidade:
            return False, "Estoque insuficiente para o produto selecionado."

        valor = preco_unitario if preco_unitario is not None else produto["preco"]
        try:
            self.item_model.create(
                {
                    "id_pedido": pedido_id,
                    "id_produto": id_produto,
                    "quantidade": quantidade,
                    "preco_unitario": valor,
                }
            )
            self.produto_model.adjust_stock(id_produto, -quantidade)
            return True, "Item adicionado ao pedido."
        except Exception as exc:
            return False, f"Erro ao adicionar item: {exc}"

    def remover_item(self, item_id: int) -> Tuple[bool, str]:
        item = self.item_model.get_by_id(item_id)
        if not item:
            return False, "Item não encontrado."
        try:
            self.item_model.delete(item_id)
            self.produto_model.adjust_stock(item["id_produto"], item["quantidade"])
            return True, "Item removido."
        except Exception as exc:
            return False, f"Erro ao remover item: {exc}"

    def relatorio_total_por_cliente(self) -> List[Dict[str, Any]]:
        return self.pedido_model.get_total_por_cliente()

    def relatorio_produtos_mais_vendidos(self) -> List[Dict[str, Any]]:
        return self.item_model.get_produtos_mais_vendidos()

    def calcular_total_pedido(self, pedido_id: int) -> float:
        itens = self.item_model.get_by_pedido(pedido_id)
        return sum(
            float(item.get("preco_unitario", 0.0)) * int(item.get("quantidade", 0))
            for item in itens
        )

    def totais_por_pedido(self) -> Dict[int, Dict[str, float]]:
        return self.item_model.get_totais_por_pedido()
