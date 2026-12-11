"""Banco de dados SQLite: criação das tabelas e funções para ler e gravar."""

import sqlite3
from pathlib import Path

from flask import g

ARQUIVO_DO_BANCO = Path(__file__).resolve().parent / "ecolife.db"


CRIAR_TABELAS = """
CREATE TABLE IF NOT EXISTS usuarios (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario      TEXT UNIQUE NOT NULL,
    nome         TEXT NOT NULL,
    senha_hash   TEXT NOT NULL,
    xp           INTEGER NOT NULL DEFAULT 0,
    calculadora  TEXT,
    melhor_seq   INTEGER NOT NULL DEFAULT 0,
    criado_em    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS missoes_feitas (
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    dia        TEXT NOT NULL,
    missao     TEXT NOT NULL,
    PRIMARY KEY (usuario_id, dia, missao)
);

CREATE TABLE IF NOT EXISTS dias_completos (
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    dia        TEXT NOT NULL,
    PRIMARY KEY (usuario_id, dia)
);

CREATE TABLE IF NOT EXISTS premios_sequencia (
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    dia        TEXT NOT NULL,
    PRIMARY KEY (usuario_id, dia)
);

CREATE TABLE IF NOT EXISTS quiz_acertos (
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    pergunta   INTEGER NOT NULL,
    PRIMARY KEY (usuario_id, pergunta)
);

CREATE TABLE IF NOT EXISTS conquistas (
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    conquista  TEXT NOT NULL,
    quando     TEXT NOT NULL,
    PRIMARY KEY (usuario_id, conquista)
);

CREATE TABLE IF NOT EXISTS xp_log (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    dia        TEXT NOT NULL,
    xp         INTEGER NOT NULL,
    motivo     TEXT,
    quando     TEXT NOT NULL
);
"""


def criar_tabelas() -> None:
    """Cria as tabelas, se ainda não existirem. É chamada quando o site liga."""
    conexao = sqlite3.connect(ARQUIVO_DO_BANCO)
    conexao.executescript(CRIAR_TABELAS)
    conexao.close()


def abrir() -> sqlite3.Connection:
    """Devolve a conexão com o banco para a página que está sendo carregada."""
    if "banco" not in g:
        g.banco = sqlite3.connect(ARQUIVO_DO_BANCO)
        g.banco.row_factory = sqlite3.Row
        g.banco.execute("PRAGMA foreign_keys = ON")
    return g.banco


def fechar(_erro=None) -> None:
    """Fecha a conexão no fim de cada requisição."""
    conexao = g.pop("banco", None)
    if conexao is not None:
        conexao.close()


def buscar_um(sql: str, parametros: tuple = ()):
    """Roda um SELECT e devolve UMA linha (ou None se não achar nada)."""
    return abrir().execute(sql, parametros).fetchone()


def buscar_todos(sql: str, parametros: tuple = ()) -> list:
    """Roda um SELECT e devolve TODAS as linhas encontradas."""
    return abrir().execute(sql, parametros).fetchall()


def executar(sql: str, parametros: tuple = ()):
    """Roda um INSERT, UPDATE ou DELETE. Lembre de chamar salvar() depois."""
    return abrir().execute(sql, parametros)


def salvar() -> None:
    """Grava de verdade no arquivo as mudanças feitas (commit)."""
    abrir().commit()
