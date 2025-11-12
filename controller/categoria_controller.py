from __future__ import annotations

from typing import Any, Dict, List, Tuple

try:
    from ..model.categoria_model import CategoriaModel
    from ..model.produto_model import ProdutoModel
except (ImportError, ValueError):
    from model.categoria_model import CategoriaModel
    from model.produto_model import ProdutoModel


class CategoriaController:
    def __init__(self) -> None:
        self.model = CategoriaModel()
        self.produto_model = ProdutoModel()

    def listar(self) -> List[Dict[str, Any]]:
        return self.model.get_all()

    def criar(self, nome_categoria: str) -> Tuple[bool, str]:
        try:
            self.model.create({"nome_categoria": nome_categoria})
            return True, "Categoria criada com sucesso."
        except Exception as exc:  # sqlite3 raises generic exceptions
            return False, f"Erro ao criar categoria: {exc}"

    def atualizar(self, categoria_id: int, nome_categoria: str) -> Tuple[bool, str]:
        try:
            self.model.update(categoria_id, {"nome_categoria": nome_categoria})
            return True, "Categoria atualizada."
        except Exception as exc:
            return False, f"Erro ao atualizar categoria: {exc}"

    def excluir(self, categoria_id: int) -> Tuple[bool, str]:
        if self.produto_model.exists_in_category(categoria_id):
            return False, "Categoria possui produtos vinculados. Transfira ou remova os produtos antes."
        try:
            self.model.delete(categoria_id)
            return True, "Categoria removida."
        except Exception as exc:
            return False, f"Erro ao remover categoria: {exc}"
