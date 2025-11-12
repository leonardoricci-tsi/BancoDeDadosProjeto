from __future__ import annotations

from typing import Any, Dict, List, Tuple

try:
    from ..model.produto_model import ProdutoModel
except (ImportError, ValueError):
    from model.produto_model import ProdutoModel


class ProdutoController:
    def __init__(self) -> None:
        self.model = ProdutoModel()

    def listar(self, incluir_categoria: bool = False) -> List[Dict[str, Any]]:
        if incluir_categoria:
            return self.model.get_with_category()
        return self.model.get_all()

    def criar(self, dados: Dict[str, Any]) -> Tuple[bool, str]:
        try:
            nome = dados.get("nome_produto", "").strip()
            categoria_id = dados.get("id_categoria")
            if nome and categoria_id is not None:
                if self.model.exists_by_name_and_category(nome, categoria_id):
                    return (
                        False,
                        "Produto já cadastrado nessa categoria. Utilize a aba Atualizar para editar.",
                    )
            self.model.create(dados)
            return True, "Produto criado com sucesso."
        except Exception as exc:
            return False, f"Erro ao criar produto: {exc}"

    def atualizar(self, produto_id: int, dados: Dict[str, Any]) -> Tuple[bool, str]:
        try:
            self.model.update(produto_id, dados)
            return True, "Produto atualizado."
        except Exception as exc:
            return False, f"Erro ao atualizar produto: {exc}"

    def excluir(self, produto_id: int) -> Tuple[bool, str]:
        try:
            self.model.delete(produto_id)
            return True, "Produto removido."
        except Exception as exc:
            return False, f"Erro ao remover produto: {exc}"

    def ajustar_estoque(self, produto_id: int, delta: int) -> Tuple[bool, str]:
        try:
            self.model.adjust_stock(produto_id, delta)
            return True, "Estoque atualizado."
        except Exception as exc:
            return False, f"Erro ao ajustar estoque: {exc}"

    def estoque_abaixo_de(self, limite: int) -> List[Dict[str, Any]]:
        return self.model.get_low_stock(limite)
