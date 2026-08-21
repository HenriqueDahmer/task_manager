"""
models/category_model.py - Model de Categorias
"""
from database.db import get_connection


class CategoryModel:
    @staticmethod
    def get_all() -> list:
        conn = get_connection()
        rows = conn.execute("SELECT * FROM categories ORDER BY name").fetchall()
        conn.close()
        return [dict(r) for r in rows]
