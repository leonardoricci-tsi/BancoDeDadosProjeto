from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, Iterable, List, Tuple

try:
    from ..database import get_connection
except (ImportError, ValueError):
    from database import get_connection


class BaseModel(ABC):
    @property
    @abstractmethod
    def table_name(self) -> str:
        raise NotImplementedError

    @property
    @abstractmethod
    def primary_key(self) -> str:
        raise NotImplementedError

    @property
    @abstractmethod
    def columns(self) -> Tuple[str, ...]:
        raise NotImplementedError

    def _execute(self, query: str, params: Iterable[Any] = ()) -> None:
        with get_connection() as conn:
            conn.execute(query, tuple(params))
            conn.commit()

    def _query(self, query: str, params: Iterable[Any] = ()) -> List[Dict[str, Any]]:
        with get_connection() as conn:
            cursor = conn.execute(query, tuple(params))
            rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def create(self, data: Dict[str, Any]) -> int:
        fields = [key for key in data.keys() if key in self.columns]
        if not fields:
            raise ValueError("Nenhum campo válido fornecido para criar o registro.")
        placeholders = ", ".join(["?" for _ in fields])
        columns_str = ", ".join(fields)
        query = f"INSERT INTO {self.table_name} ({columns_str}) VALUES ({placeholders})"
        values = [data[field] for field in fields]
        with get_connection() as conn:
            cursor = conn.execute(query, values)
            conn.commit()
            return cursor.lastrowid

    def get_all(self) -> List[Dict[str, Any]]:
        query = f"SELECT * FROM {self.table_name}"
        return self._query(query)

    def get_by_id(self, record_id: Any) -> Dict[str, Any] | None:
        query = f"SELECT * FROM {self.table_name} WHERE {self.primary_key} = ?"
        results = self._query(query, (record_id,))
        return results[0] if results else None

    def update(self, record_id: Any, data: Dict[str, Any]) -> None:
        fields = [key for key in data.keys() if key in self.columns]
        if not fields:
            raise ValueError("Nenhum campo válido fornecido para atualizar o registro.")
        set_clause = ", ".join([f"{field} = ?" for field in fields])
        query = f"UPDATE {self.table_name} SET {set_clause} WHERE {self.primary_key} = ?"
        values = [data[field] for field in fields]
        values.append(record_id)
        self._execute(query, values)

    def delete(self, record_id: Any) -> None:
        query = f"DELETE FROM {self.table_name} WHERE {self.primary_key} = ?"
        self._execute(query, (record_id,))
