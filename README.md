# Task Manager — CherryPy + SQLite + MVC

Sistema CRUD de gerenciamento de tarefas construído com **CherryPy** e **SQLite**,
seguindo a arquitetura **Model-View-Controller (MVC)**.

---

## ⚙️ Como executar

```bash
# 1. Instale a dependência
pip install CherryPy

# 2. Entre na pasta do projeto
cd task_manager

# 3. Inicie o servidor
python app.py
```

Acesse: **http://127.0.0.1:8080**

---

## 📁 Estrutura do Projeto (MVC)

```
task_manager/
│
├── app.py                         # Ponto de entrada — configura e inicia o CherryPy
│
├── database/
│   └── db.py                      # Conexão SQLite e inicialização das tabelas
│
├── models/                        ← MODEL
│   ├── task_model.py              # CRUD de tarefas (SQL puro)
│   └── category_model.py         # Leitura de categorias
│
├── views/                         ← VIEW
│   └── templates.py               # Geração de HTML (motor de templates Python puro)
│
├── controllers/                   ← CONTROLLER
│   ├── root_controller.py         # Rota raiz "/" → Dashboard
│   └── task_controller.py         # Rotas /tasks/* → CRUD completo
│
└── static/
    ├── css/style.css              # Interface dark mode
    └── js/app.js                  # Modal de confirmação e interações
```

---

## 🔁 Fluxo MVC

```
Navegador  →  CherryPy Router
               ↓
           Controller  →  Model  →  SQLite (tasks.db)
               ↓              ↑
            View  ←───────────┘
               ↓
           HTML renderizado ao cliente
```

---

## 🛣️ Rotas HTTP

| Método | Rota                   | Descrição                        |
|--------|------------------------|----------------------------------|
| GET    | `/`                    | Dashboard com estatísticas       |
| GET    | `/tasks`               | Listagem com filtros             |
| GET    | `/tasks/new`           | Formulário de criação            |
| POST   | `/tasks/new`           | **CREATE** — salva nova tarefa   |
| GET    | `/tasks/<id>`          | Detalhe de uma tarefa            |
| GET    | `/tasks/<id>/edit`     | Formulário de edição             |
| POST   | `/tasks/<id>/edit`     | **UPDATE** — atualiza tarefa     |
| POST   | `/tasks/<id>/delete`   | **DELETE** — remove tarefa       |

---

## 🗄️ Banco de Dados (SQLite)

**Tabela `tasks`**

| Coluna       | Tipo    | Descrição                              |
|--------------|---------|----------------------------------------|
| id           | INTEGER | PK autoincrement                       |
| title        | TEXT    | Título da tarefa (obrigatório)         |
| description  | TEXT    | Descrição detalhada                    |
| status       | TEXT    | `pendente` / `em andamento` / `concluída` |
| priority     | TEXT    | `baixa` / `média` / `alta`            |
| category_id  | INTEGER | FK → categories.id                    |
| created_at   | TEXT    | Data/hora de criação                   |
| updated_at   | TEXT    | Atualizado por TRIGGER automaticamente |

**Tabela `categories`**

| Coluna | Tipo    | Descrição    |
|--------|---------|--------------|
| id     | INTEGER | PK           |
| name   | TEXT    | Nome único   |

Categorias padrão: `Trabalho`, `Pessoal`, `Estudo`, `Saúde`

---

## ✅ Funcionalidades

- [x] **Dashboard** com contadores e barra de progresso
- [x] **Listagem** com filtros por status, prioridade e categoria
- [x] **Criação** de tarefas com validação server-side
- [x] **Visualização** detalhada de uma tarefa
- [x] **Edição** completa dos campos
- [x] **Exclusão** com modal de confirmação
- [x] Interface **dark mode** responsiva
- [x] Arquitetura **MVC** clara e separada
