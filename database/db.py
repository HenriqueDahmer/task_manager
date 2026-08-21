"""
database/db.py - Gerenciamento da conexão com SQLite
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "tasks.db")


def get_connection():
    """Retorna uma conexão com o banco de dados SQLite."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Retorna linhas como dicionários
    return conn


def init_db():
    """Inicializa o banco de dados criando as tabelas necessárias."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS categories (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            name    TEXT NOT NULL UNIQUE
        );

        INSERT OR IGNORE INTO categories (name) VALUES
            ('Trabalho'), ('Pessoal'), ('Estudo'), ('Saúde');

        CREATE TABLE IF NOT EXISTS tasks (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT    NOT NULL,
            description TEXT,
            status      TEXT    NOT NULL DEFAULT 'pendente'
                        CHECK(status IN ('pendente', 'em andamento', 'concluída')),
            priority    TEXT    NOT NULL DEFAULT 'média'
                        CHECK(priority IN ('baixa', 'média', 'alta')),
            category_id INTEGER REFERENCES categories(id),
            created_at  TEXT    NOT NULL DEFAULT (datetime('now','localtime')),
            updated_at  TEXT    NOT NULL DEFAULT (datetime('now','localtime'))
        );

        CREATE TRIGGER IF NOT EXISTS tasks_updated_at
        AFTER UPDATE ON tasks
        BEGIN
            UPDATE tasks SET updated_at = datetime('now','localtime')
            WHERE id = NEW.id;
        END;
    """)
    conn.commit()
    conn.close()
    print(f"[DB] Banco inicializado em: {DB_PATH}")
