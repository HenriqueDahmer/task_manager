"""
app.py - Ponto de entrada da aplicação Task Manager
Executa: python app.py
Acesse: http://127.0.0.1:8080
"""
import os
import cherrypy

from database.db import init_db
from controllers.root_controller import RootController


def main():
    # 1. Inicializa o banco de dados
    init_db()

    # 2. Configuração global do CherryPy
    cherrypy.config.update({
        "server.socket_host": "127.0.0.1",
        "server.socket_port": 8080,
        "engine.autoreload.on": True,
        "error_page.default": RootController().error_page,
    })

    # 3. Configuração da aplicação (arquivos estáticos)
    app_conf = {
        "/": {
            "tools.sessions.on": True,
            "tools.sessions.timeout": 60,
        },
        "/static": {
            "tools.staticdir.on": True,
            "tools.staticdir.dir": os.path.join(
                os.path.dirname(os.path.abspath(__file__)), "static"
            ),
        },
    }

    # 4. Monta e inicia
    cherrypy.quickstart(RootController(), "/", app_conf)


if __name__ == "__main__":
    main()
