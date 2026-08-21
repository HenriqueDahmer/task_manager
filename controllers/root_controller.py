"""
controllers/root_controller.py - Controller raiz (Dashboard)
"""
import cherrypy

from models.task_model import TaskModel
from views import templates
from controllers.task_controller import TaskController


class RootController:
    """Monta a árvore de rotas do CherryPy."""

    # Monta o sub-controller em /tasks
    tasks = TaskController()

    @cherrypy.expose
    def index(self):
        stats = TaskModel.get_stats()
        return templates.render_dashboard(stats)

    # Página de erro personalizada
    @cherrypy.expose
    def error_page(self, status, message, traceback, version):
        code = int(str(status).split()[0])
        return templates.render_error(code, message)
