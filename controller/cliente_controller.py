from __future__ import annotations

import sqlite3
from typing import Any, Dict, List, Tuple

try:
    from ..model.cliente_model import ClienteModel
except (ImportError, ValueError):
    from model.cliente_model import ClienteModel


class ClienteController:
    def __init__(self) -> None:
        self.model = ClienteModel()

    def listar(self) -> List[Dict[str, Any]]:
        return self.model.get_all()

    def criar(self, dados: Dict[str, Any]) -> Tuple[bool, str]:
        try:
            self.model.create(dados)
            return True, "Cliente cadastrado com sucesso."
        except sqlite3.IntegrityError as exc:
            mensagem = str(exc)
            if "cliente.cpf" in mensagem:
                return False, "Já existe um cliente com este CPF."
            if "cliente.email" in mensagem:
                return False, "Já existe um cliente com este email."
            return False, "Dados duplicados para o cliente."
        except Exception as exc:
            return False, f"Erro ao cadastrar cliente: {exc}"

    def atualizar(self, cliente_id: int, dados: Dict[str, Any]) -> Tuple[bool, str]:
        try:
            self.model.update(cliente_id, dados)
            return True, "Cliente atualizado."
        except sqlite3.IntegrityError as exc:
            mensagem = str(exc)
            if "cliente.cpf" in mensagem:
                return False, "Outro cliente já utiliza este CPF."
            if "cliente.email" in mensagem:
                return False, "Outro cliente já utiliza este email."
            return False, "Dados duplicados para o cliente."
        except Exception as exc:
            return False, f"Erro ao atualizar cliente: {exc}"

    def excluir(self, cliente_id: int) -> Tuple[bool, str]:
        try:
            self.model.delete(cliente_id)
            return True, "Cliente removido."
        except Exception as exc:
            return False, f"Erro ao remover cliente: {exc}"
