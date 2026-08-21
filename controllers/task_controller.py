"""
controllers/task_controller.py - Controller de Tarefas (CherryPy)
Responsabilidade: receber requisições HTTP, chamar o Model e devolver a View.
"""
import cherrypy

from models.task_model import TaskModel
from models.category_model import CategoryModel
from views import templates


class TaskController:
    """
    Rotas gerenciadas:
      GET  /tasks              → listar
      GET  /tasks/new          → formulário de criação
      POST /tasks/new          → criar
      GET  /tasks/{id}         → detalhe
      GET  /tasks/{id}/edit    → formulário de edição
      POST /tasks/{id}/edit    → atualizar  (body: _method=PUT)
      POST /tasks/{id}/delete  → excluir    (body: _method=DELETE)
    """

    # ------------------------------------------------------------------
    # /tasks  (listagem)
    # ------------------------------------------------------------------
    @cherrypy.expose
    def index(self, status="", priority="", category="", flash=""):
        filters = {
            "status":   status,
            "priority": priority,
            "category": int(category) if category else None,
        }
        tasks      = TaskModel.get_all(status or None, priority or None,
                                       int(category) if category else None)
        categories = CategoryModel.get_all()
        return templates.render_task_list(tasks, filters, categories, flash or None)

    # ------------------------------------------------------------------
    # /tasks/new  (criar)
    # ------------------------------------------------------------------
    @cherrypy.expose
    def new(self, **post_data):
        categories = CategoryModel.get_all()

        if cherrypy.request.method == "POST":
            errors, task_data = self._validate(post_data)
            if errors:
                return templates.render_task_form(post_data, categories, errors)

            TaskModel.create(**task_data)
            raise cherrypy.HTTPRedirect("/tasks?flash=Tarefa+criada+com+sucesso!")

        return templates.render_task_form(categories=categories)

    # ------------------------------------------------------------------
    # /tasks/{id}  (detalhe) e sub-rotas
    # ------------------------------------------------------------------
    @cherrypy.expose
    def default(self, task_id, action=None, **post_data):
        """
        Captura:
          /tasks/<id>           → detalhe
          /tasks/<id>/edit      → editar
          /tasks/<id>/delete    → deletar (via POST)
        """
        try:
            task_id = int(task_id)
        except (ValueError, TypeError):
            raise cherrypy.HTTPError(404, "ID inválido")

        # ── DELETE (/tasks/<id>/delete POST) ──────────────────────────
        if action == "delete" and cherrypy.request.method == "POST":
            found = TaskModel.delete(task_id)
            if not found:
                raise cherrypy.HTTPError(404, "Tarefa não encontrada")
            raise cherrypy.HTTPRedirect("/tasks?flash=Tarefa+excluída+com+sucesso!")

        task = TaskModel.get_by_id(task_id)
        if task is None:
            raise cherrypy.HTTPError(404, "Tarefa não encontrada")

        # ── EDIT form  (/tasks/<id>/edit GET) ─────────────────────────
        if action == "edit" and cherrypy.request.method == "GET":
            categories = CategoryModel.get_all()
            return templates.render_task_form(task, categories)

        # ── UPDATE  (/tasks/<id>/edit POST com _method=PUT) ───────────
        if action == "edit" and cherrypy.request.method == "POST":
            categories = CategoryModel.get_all()
            errors, task_data = self._validate(post_data)
            if errors:
                merged = {**task, **post_data}
                return templates.render_task_form(merged, categories, errors)

            TaskModel.update(task_id, **task_data)
            raise cherrypy.HTTPRedirect(
                f"/tasks/{task_id}?flash=Tarefa+atualizada!")

        # ── DETAIL  (/tasks/<id>) ─────────────────────────────────────
        if action is None:
            return templates.render_task_detail(task)

        raise cherrypy.HTTPError(404, "Rota não encontrada")

    # ------------------------------------------------------------------
    # Validação interna
    # ------------------------------------------------------------------
    @staticmethod
    def _validate(data: dict):
        errors = []
        title = (data.get("title") or "").strip()
        if not title:
            errors.append("O título é obrigatório.")
        if len(title) > 200:
            errors.append("O título deve ter no máximo 200 caracteres.")

        valid_status = {"pendente", "em andamento", "concluída"}
        if data.get("status") not in valid_status:
            errors.append("Status inválido.")

        valid_priority = {"baixa", "média", "alta"}
        if data.get("priority") not in valid_priority:
            errors.append("Prioridade inválida.")

        category_id = None
        raw_cat = data.get("category_id", "")
        if raw_cat:
            try:
                category_id = int(raw_cat)
            except ValueError:
                errors.append("Categoria inválida.")

        task_data = {
            "title":       title,
            "description": (data.get("description") or "").strip(),
            "status":      data.get("status", "pendente"),
            "priority":    data.get("priority", "média"),
            "category_id": category_id,
        }
        return errors, task_data
