"""
views/templates.py - Motor de templates HTML puro (sem dependências externas).
Responsabilidade: renderizar o HTML que será enviado ao cliente.
"""


def _base(title: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} | Task Manager</title>
  <link rel="stylesheet" href="/static/css/style.css">
</head>
<body>
  <header>
    <div class="brand">
      <span class="brand-icon">✅</span>
      <span class="brand-text">Task<strong>Manager</strong></span>
    </div>
    <nav>
      <a href="/">Dashboard</a>
      <a href="/tasks">Tarefas</a>
      <a href="/tasks/new">+ Nova Tarefa</a>
    </nav>
  </header>
  <main>
    {body}
  </main>
  <footer>
    <p>Task Manager &mdash; CherryPy + SQLite &mdash; Arquitetura MVC</p>
  </footer>
  <script src="/static/js/app.js"></script>
</body>
</html>"""


# ──────────────────────────────────────────────
# DASHBOARD
# ──────────────────────────────────────────────
def render_dashboard(stats: dict) -> str:
    total        = stats.get("total", 0) or 0
    pendentes    = stats.get("pendentes", 0) or 0
    em_andamento = stats.get("em_andamento", 0) or 0
    concluidas   = stats.get("concluidas", 0) or 0
    pct = int((concluidas / total * 100)) if total else 0

    body = f"""
    <section class="dashboard">
      <h1>Dashboard</h1>
      <div class="stats-grid">
        <div class="stat-card total">
          <span class="stat-number">{total}</span>
          <span class="stat-label">Total de Tarefas</span>
        </div>
        <div class="stat-card pending">
          <span class="stat-number">{pendentes}</span>
          <span class="stat-label">Pendentes</span>
        </div>
        <div class="stat-card progress">
          <span class="stat-number">{em_andamento}</span>
          <span class="stat-label">Em Andamento</span>
        </div>
        <div class="stat-card done">
          <span class="stat-number">{concluidas}</span>
          <span class="stat-label">Concluídas</span>
        </div>
      </div>
      <div class="progress-bar-wrap">
        <label>Progresso geral: {pct}% concluído</label>
        <div class="progress-bar"><div class="progress-fill" style="width:{pct}%"></div></div>
      </div>
      <div class="dashboard-actions">
        <a class="btn btn-primary" href="/tasks/new">+ Criar Nova Tarefa</a>
        <a class="btn btn-secondary" href="/tasks">Ver Todas as Tarefas</a>
      </div>
    </section>"""
    return _base("Dashboard", body)


# ──────────────────────────────────────────────
# LISTA DE TAREFAS
# ──────────────────────────────────────────────
def render_task_list(tasks: list, filters: dict, categories: list,
                     flash: str = None) -> str:
    flash_html = f'<div class="flash">{flash}</div>' if flash else ""

    # Opções de filtro
    def opt(val, label, current):
        sel = 'selected' if val == current else ''
        return f'<option value="{val}" {sel}>{label}</option>'

    status_opts = (
        opt("", "Todos os status", filters.get("status", "")) +
        opt("pendente", "Pendente", filters.get("status", "")) +
        opt("em andamento", "Em Andamento", filters.get("status", "")) +
        opt("concluída", "Concluída", filters.get("status", ""))
    )
    priority_opts = (
        opt("", "Todas as prioridades", filters.get("priority", "")) +
        opt("alta", "Alta", filters.get("priority", "")) +
        opt("média", "Média", filters.get("priority", "")) +
        opt("baixa", "Baixa", filters.get("priority", ""))
    )
    cat_opts = opt("", "Todas as categorias", str(filters.get("category", "")))
    for c in categories:
        cat_opts += opt(str(c["id"]), c["name"], str(filters.get("category", "")))

    # Linhas da tabela
    rows_html = ""
    if not tasks:
        rows_html = '<tr><td colspan="7" class="empty">Nenhuma tarefa encontrada.</td></tr>'
    else:
        for t in tasks:
            prio_class = {"alta": "high", "média": "mid", "baixa": "low"}.get(t["priority"], "")
            status_class = {
                "pendente": "s-pending",
                "em andamento": "s-progress",
                "concluída": "s-done"
            }.get(t["status"], "")
            rows_html += f"""
            <tr>
              <td class="td-id">#{t['id']}</td>
              <td class="td-title"><a href="/tasks/{t['id']}">{t['title']}</a></td>
              <td><span class="badge {status_class}">{t['status']}</span></td>
              <td><span class="badge prio {prio_class}">{t['priority']}</span></td>
              <td>{t.get('category_name') or '—'}</td>
              <td class="td-date">{t['created_at'][:10]}</td>
              <td class="td-actions">
                <a class="btn btn-sm btn-edit" href="/tasks/{t['id']}/edit">✏️</a>
                <button class="btn btn-sm btn-delete"
                  onclick="confirmDelete({t['id']}, '{t['title']}')">🗑️</button>
              </td>
            </tr>"""

    body = f"""
    <section class="list-section">
      <div class="list-header">
        <h1>Tarefas <span class="count">({len(tasks)})</span></h1>
        <a class="btn btn-primary" href="/tasks/new">+ Nova Tarefa</a>
      </div>
      {flash_html}
      <form class="filter-bar" method="get" action="/tasks">
        <select name="status">{status_opts}</select>
        <select name="priority">{priority_opts}</select>
        <select name="category">{cat_opts}</select>
        <button type="submit" class="btn btn-secondary">Filtrar</button>
        <a href="/tasks" class="btn btn-ghost">Limpar</a>
      </form>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>#</th><th>Título</th><th>Status</th>
              <th>Prioridade</th><th>Categoria</th><th>Criado em</th><th>Ações</th>
            </tr>
          </thead>
          <tbody>{rows_html}</tbody>
        </table>
      </div>
    </section>
    <div id="delete-modal" class="modal hidden">
      <div class="modal-box">
        <p>Deseja excluir a tarefa <strong id="modal-title"></strong>?</p>
        <form id="delete-form" method="post">
          <input type="hidden" name="_method" value="DELETE">
          <button type="submit" class="btn btn-danger">Excluir</button>
          <button type="button" class="btn btn-ghost" onclick="closeModal()">Cancelar</button>
        </form>
      </div>
    </div>"""
    return _base("Tarefas", body)


# ──────────────────────────────────────────────
# DETALHE DA TAREFA
# ──────────────────────────────────────────────
def render_task_detail(task: dict) -> str:
    desc = task.get("description") or "<em>Sem descrição</em>"
    status_class = {
        "pendente": "s-pending",
        "em andamento": "s-progress",
        "concluída": "s-done"
    }.get(task["status"], "")
    prio_class = {"alta": "high", "média": "mid", "baixa": "low"}.get(task["priority"], "")

    body = f"""
    <section class="detail-section">
      <div class="detail-header">
        <a href="/tasks" class="btn btn-ghost">← Voltar</a>
        <div class="detail-actions">
          <a href="/tasks/{task['id']}/edit" class="btn btn-edit">✏️ Editar</a>
          <button class="btn btn-danger"
            onclick="confirmDelete({task['id']}, '{task['title']}')">🗑️ Excluir</button>
        </div>
      </div>
      <div class="detail-card">
        <h1>{task['title']}</h1>
        <div class="detail-meta">
          <span class="badge {status_class}">{task['status']}</span>
          <span class="badge prio {prio_class}">{task['priority']}</span>
          <span class="meta-cat">📁 {task.get('category_name') or 'Sem categoria'}</span>
        </div>
        <div class="detail-desc">{desc}</div>
        <div class="detail-dates">
          <span>Criado: {task['created_at']}</span>
          <span>Atualizado: {task['updated_at']}</span>
        </div>
      </div>
    </section>
    <div id="delete-modal" class="modal hidden">
      <div class="modal-box">
        <p>Deseja excluir <strong id="modal-title"></strong>?</p>
        <form id="delete-form" method="post">
          <input type="hidden" name="_method" value="DELETE">
          <button type="submit" class="btn btn-danger">Excluir</button>
          <button type="button" class="btn btn-ghost" onclick="closeModal()">Cancelar</button>
        </form>
      </div>
    </div>"""
    return _base(task["title"], body)


# ──────────────────────────────────────────────
# FORMULÁRIO (CREATE / EDIT)
# ──────────────────────────────────────────────
def render_task_form(task: dict = None, categories: list = None,
                     errors: list = None) -> str:
    is_edit  = task is not None and task.get("id")
    title    = "Editar Tarefa" if is_edit else "Nova Tarefa"
    action   = f"/tasks/{task['id']}/edit" if is_edit else "/tasks/new"
    btn_text = "Salvar Alterações" if is_edit else "Criar Tarefa"

    def val(field, default=""):
        return (task or {}).get(field, default)

    def status_opt(v, label):
        sel = "selected" if val("status") == v else ""
        return f'<option value="{v}" {sel}>{label}</option>'

    def prio_opt(v, label):
        sel = "selected" if val("priority") == v else ""
        return f'<option value="{v}" {sel}>{label}</option>'

    status_opts  = status_opt("pendente", "Pendente") + \
                   status_opt("em andamento", "Em Andamento") + \
                   status_opt("concluída", "Concluída")

    priority_opts = prio_opt("alta", "Alta") + \
                    prio_opt("média", "Média") + \
                    prio_opt("baixa", "Baixa")

    cat_opts = '<option value="">Sem categoria</option>'
    for c in (categories or []):
        sel = "selected" if str(val("category_id")) == str(c["id"]) else ""
        cat_opts += f'<option value="{c["id"]}" {sel}>{c["name"]}</option>'

    errors_html = ""
    if errors:
        items = "".join(f"<li>{e}</li>" for e in errors)
        errors_html = f'<ul class="errors">{items}</ul>'

    body = f"""
    <section class="form-section">
      <div class="form-header">
        <a href="/tasks" class="btn btn-ghost">← Voltar</a>
        <h1>{title}</h1>
      </div>
      {errors_html}
      <form class="task-form" method="post" action="{action}">
        {"<input type='hidden' name='_method' value='PUT'>" if is_edit else ""}
        <div class="form-group">
          <label for="title">Título *</label>
          <input id="title" name="title" type="text"
                 value="{val('title')}" placeholder="Ex.: Revisar relatório" required>
        </div>
        <div class="form-group">
          <label for="description">Descrição</label>
          <textarea id="description" name="description"
                    rows="4" placeholder="Detalhes da tarefa...">{val('description')}</textarea>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label for="status">Status</label>
            <select id="status" name="status">{status_opts}</select>
          </div>
          <div class="form-group">
            <label for="priority">Prioridade</label>
            <select id="priority" name="priority">{priority_opts}</select>
          </div>
          <div class="form-group">
            <label for="category_id">Categoria</label>
            <select id="category_id" name="category_id">{cat_opts}</select>
          </div>
        </div>
        <div class="form-actions">
          <button type="submit" class="btn btn-primary">{btn_text}</button>
          <a href="/tasks" class="btn btn-ghost">Cancelar</a>
        </div>
      </form>
    </section>"""
    return _base(title, body)


# ──────────────────────────────────────────────
# ERRO 404 / GENÉRICO
# ──────────────────────────────────────────────
def render_error(code: int, message: str) -> str:
    body = f"""
    <section class="error-section">
      <div class="error-code">{code}</div>
      <p class="error-msg">{message}</p>
      <a class="btn btn-primary" href="/">Voltar ao início</a>
    </section>"""
    return _base(f"Erro {code}", body)
