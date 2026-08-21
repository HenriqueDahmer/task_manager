"""
models/task_model.py - Model de Tarefas (acesso ao banco de dados)
Responsabilidade: toda a lógica de persistência e regras de negócio dos dados.
"""
from database.db import get_connection


class TaskModel:
    # ------------------------------------------------------------------
    # CREATE
    # ------------------------------------------------------------------
    @staticmethod
    def create(title: str, description: str, status: str,
                priority: str, category_id: int) -> int:
        """Insere uma nova tarefa e retorna o id gerado."""
        sql = """
            INSERT INTO tasks (title, description, status, priority, category_id)
            VALUES (?, ?, ?, ?, ?)
        """
        conn = get_connection()
        cur = conn.execute(sql, (title, description, status, priority, category_id or None))
        conn.commit()
        new_id = cur.lastrowid
        conn.close()
        return new_id

    # ------------------------------------------------------------------
    # READ
    # ------------------------------------------------------------------
    @staticmethod
    def get_all(status_filter: str = None, priority_filter: str = None,
                category_filter: int = None) -> list:
        """Retorna todas as tarefas, com filtros opcionais."""
        sql = """
            SELECT t.*, c.name AS category_name
            FROM tasks t
            LEFT JOIN categories c ON t.category_id = c.id
            WHERE 1=1
        """
        params = []
        if status_filter:
            sql += " AND t.status = ?"
            params.append(status_filter)
        if priority_filter:
            sql += " AND t.priority = ?"
            params.append(priority_filter)
        if category_filter:
            sql += " AND t.category_id = ?"
            params.append(category_filter)
        sql += " ORDER BY t.created_at DESC"

        conn = get_connection()
        rows = conn.execute(sql, params).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get_by_id(task_id: int) -> dict | None:
        """Retorna uma tarefa pelo id, ou None se não existir."""
        sql = """
            SELECT t.*, c.name AS category_name
            FROM tasks t
            LEFT JOIN categories c ON t.category_id = c.id
            WHERE t.id = ?
        """
        conn = get_connection()
        row = conn.execute(sql, (task_id,)).fetchone()
        conn.close()
        return dict(row) if row else None

    @staticmethod
    def get_stats() -> dict:
        """Retorna estatísticas gerais das tarefas."""
        sql = """
            SELECT
                COUNT(*) AS total,
                SUM(status = 'pendente')      AS pendentes,
                SUM(status = 'em andamento')  AS em_andamento,
                SUM(status = 'concluída')     AS concluidas
            FROM tasks
        """
        conn = get_connection()
        row = conn.execute(sql).fetchone()
        conn.close()
        return dict(row) if row else {}

    # ------------------------------------------------------------------
    # UPDATE
    # ------------------------------------------------------------------
    @staticmethod
    def update(task_id: int, title: str, description: str,
                status: str, priority: str, category_id: int) -> bool:
        """Atualiza os dados de uma tarefa. Retorna True se algo foi alterado."""
        sql = """
            UPDATE tasks
            SET title=?, description=?, status=?, priority=?, category_id=?
            WHERE id=?
        """
        conn = get_connection()
        cur = conn.execute(sql, (title, description, status, priority,
                                 category_id or None, task_id))
        conn.commit()
        affected = cur.rowcount
        conn.close()
        return affected > 0

    # ------------------------------------------------------------------
    # DELETE
    # ------------------------------------------------------------------
    @staticmethod
    def delete(task_id: int) -> bool:
        """Remove uma tarefa. Retorna True se algo foi deletado."""
        conn = get_connection()
        cur = conn.execute("DELETE FROM tasks WHERE id=?", (task_id,))
        conn.commit()
        affected = cur.rowcount
        conn.close()
        return affected > 0
