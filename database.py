import sqlite3
from pathlib import Path
from typing import Generator, Optional

DB_FILE = Path(__file__).resolve().parent / "loja.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database() -> None:
    schema_statements = [
        """
        CREATE TABLE IF NOT EXISTS categoria (
            id_categoria INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_categoria TEXT NOT NULL UNIQUE
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS produto (
            id_produto INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_produto TEXT NOT NULL,
            descricao TEXT,
            preco REAL NOT NULL,
            estoque INTEGER NOT NULL DEFAULT 0,
            id_categoria INTEGER NOT NULL,
            FOREIGN KEY (id_categoria) REFERENCES categoria(id_categoria) ON DELETE RESTRICT
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS cliente (
            id_cliente INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            cpf TEXT NOT NULL UNIQUE,
            telefone TEXT,
            endereco TEXT,
            data_cadastro TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS pedidos (
            id_pedido INTEGER PRIMARY KEY AUTOINCREMENT,
            data_pedido TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            id_cliente INTEGER NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (id_cliente) REFERENCES cliente(id_cliente) ON DELETE CASCADE
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS itens_pedido (
            id_item INTEGER PRIMARY KEY AUTOINCREMENT,
            id_pedido INTEGER NOT NULL,
            id_produto INTEGER NOT NULL,
            quantidade INTEGER NOT NULL,
            preco_unitario REAL NOT NULL,
            FOREIGN KEY (id_pedido) REFERENCES pedidos(id_pedido) ON DELETE CASCADE,
            FOREIGN KEY (id_produto) REFERENCES produto(id_produto) ON DELETE RESTRICT
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS pagamento (
            id_pagamento INTEGER PRIMARY KEY AUTOINCREMENT,
            id_pedido INTEGER NOT NULL,
            valor_pago REAL NOT NULL,
            forma_pagamento TEXT NOT NULL,
            data_pagamento TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            status_pagamento TEXT NOT NULL,
            FOREIGN KEY (id_pedido) REFERENCES pedidos(id_pedido) ON DELETE CASCADE,
            UNIQUE (id_pedido)
        )
        """,
    ]

    with get_connection() as conn:
        cursor = conn.cursor()
        for statement in schema_statements:
            cursor.execute(statement)
        conn.commit()


__all__ = ["get_connection", "initialize_database", "DB_FILE"]
