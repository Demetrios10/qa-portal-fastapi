# QA Portal

Portal de tarefas em **Python + FastAPI + Jinja2**, construído com **Clean Architecture** e **Clean Code**, pensado como projeto de portfólio de QA: tem regras de negócio claras, interface web com `data-testid` em todos os elementos, API REST documentada e uma suíte de testes em várias camadas (unitário, integração, API e E2E com Playwright).

## Funcionalidades

- Cadastro, login e logout (sessão por cookie assinado com HMAC)
- CRUD de tarefas com título, descrição, prioridade e data limite
- Fluxo de status: **Pendente → Em andamento → Concluída** (com reabertura)
- Busca por texto, filtro por status e painel com totais e tarefas atrasadas
- Confirmação de exclusão via `confirm()` do navegador (bom para treinar *dialogs* no Playwright)
- API REST com token Bearer e Swagger em `/docs`

## Arquitetura

```
src/portal/
├── domain/            # Regras de negócio puras (sem framework)
│   ├── entities.py        Task, User, Priority, TaskStatus + validações
│   ├── exceptions.py      Erros de negócio
│   └── repositories.py    Interfaces (portas) de persistência
├── application/       # Casos de uso: orquestram o domínio
│   ├── ports.py           Interfaces de serviços (hash de senha, relógio)
│   ├── dtos.py            Entradas e saídas dos casos de uso
│   └── use_cases/         RegisterUser, CreateTask, ChangeTaskStatus...
├── infrastructure/    # Detalhes técnicos que implementam as portas
│   ├── persistence/       SQLite (sqlite3 da biblioteca padrão)
│   ├── security/          PBKDF2 para senhas, tokens HMAC
│   └── clock.py
├── presentation/      # Entrada/saída HTTP
│   ├── web/               Rotas HTML, templates Jinja2, CSS
│   ├── api/               Rotas JSON e schemas Pydantic
│   ├── dependencies.py    Autenticação via Depends
│   └── errors.py          Erro de domínio → status HTTP
├── container.py       # Composition root: monta as dependências
└── main.py            # Ponto de entrada do uvicorn
```

**Regra de dependência:** as setas apontam sempre para dentro.
`presentation → application → domain` e `infrastructure → application/domain`.
O domínio não importa nada de FastAPI, SQLite ou Jinja2, por isso é testado em milissegundos com *fakes* em memória (`tests/fakes.py`).

### Princípios de Clean Code aplicados

- **Responsabilidade única:** cada caso de uso é uma classe com um `execute()`.
- **Inversão de dependência:** casos de uso recebem interfaces (`TaskRepository`, `Clock`, `PasswordHasher`) e o `container.py` injeta as implementações.
- **Nomes que revelam intenção:** `change_status`, `is_overdue`, `allowed_transitions`.
- **Erros explícitos:** exceções de domínio específicas, traduzidas para HTTP em um único lugar.
- **Sem números mágicos:** limites como `TITLE_MAX_LENGTH` ficam em constantes.
- **Relógio injetável:** datas são testáveis sem *mock* de `datetime`.

## Como rodar

Requisitos: Python 3.11+

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

uvicorn portal.main:app --app-dir src --reload
```

- Portal: http://127.0.0.1:8000
- Swagger da API: http://127.0.0.1:8000/docs

Variáveis de ambiente opcionais: `PORTAL_DATABASE_PATH` (padrão `data/portal.db`), `PORTAL_SECRET_KEY`, `PORTAL_SESSION_MAX_AGE` (segundos).

**Segurança:** o valor padrão de `PORTAL_SECRET_KEY` é uma chave de desenvolvimento publicamente conhecida. Use o projeto somente em ambiente local (loopback) com essa configuração. Antes de expor o serviço, configure uma chave aleatória e confidencial, TLS e revise os controles de produção; não versione chaves reais nem reutilize a chave dos testes.

## Testes

```bash
pytest                         # unitários + integração + API (rápidos)
pytest tests/unit              # só regras de negócio
playwright install chromium    # uma vez só
pytest -m e2e                  # E2E com Playwright (headless)
pytest -m e2e --headed --slowmo 300   # vendo o navegador
ruff check src tests           # lint
```

| Camada | Pasta | O que cobre |
|---|---|---|
| Unitário | `tests/unit` | Entidades, casos de uso com fakes, hash e tokens |
| Integração | `tests/integration` | Repositórios SQLite reais em banco temporário |
| API | `tests/api` | Endpoints JSON e formulários HTML via `TestClient` |
| E2E | `tests/e2e` | Fluxos no navegador com **Page Object Model** |

O CI no GitHub Actions (`.github/workflows/tests.yml`) roda lint, testes e E2E a cada push.

### Evidências

- [Relatório de referência de 26/11/2026](evidencias/README.md): resultados por teste, relatórios HTML e JUnit XML e capturas dos cenários de navegador.
- [Execuções recentes do GitHub Actions](https://github.com/Demetrios10/qa-portal-fastapi/actions/workflows/tests.yml): status e logs por execução. O relatório e as capturas ficam no artefato `evidencias` por 30 dias.

Para reproduzir localmente sem sobrescrever a referência versionada, use uma pasta nova para cada execução (por exemplo, `artefatos-local`):

```bash
pytest --junitxml=artefatos-local/relatorios/backend.xml --html=artefatos-local/relatorios/backend.html --self-contained-html
EVIDENCIAS_DIR=artefatos-local pytest -m e2e --junitxml=artefatos-local/relatorios/e2e.xml --html=artefatos-local/relatorios/e2e.html --self-contained-html
python scripts/gerar_relatorio_evidencias.py artefatos-local
```

## Regras de negócio (base para casos de teste)

| ID | Regra |
|---|---|
| RN01 | Nome com 2 a 80 caracteres |
| RN02 | E-mail válido e único (sem diferenciar maiúsculas/minúsculas) |
| RN03 | Senha com no mínimo 8 caracteres, pelo menos uma letra e um número |
| RN04 | Login inválido mostra sempre a mesma mensagem, sem revelar se o e-mail existe |
| RN05 | Título da tarefa com 3 a 100 caracteres (espaços nas pontas são ignorados) |
| RN06 | Descrição com no máximo 500 caracteres |
| RN07 | Data limite não pode estar no passado; na edição, só é validada se for alterada |
| RN08 | Toda tarefa nasce **Pendente** |
| RN09 | Transições permitidas: Pendente → Em andamento; Em andamento → Concluída ou Pendente; Concluída → Pendente |
| RN10 | Tarefa atrasada = data limite passou e status diferente de Concluída |
| RN11 | Usuário só enxerga as próprias tarefas; tarefa de outro usuário retorna 404 |
| RN12 | Totais do painel consideram todas as tarefas do usuário, independentemente do filtro |

## API REST

| Método | Rota | Descrição | Sucesso | Erros |
|---|---|---|---|---|
| POST | `/api/auth/register` | Cria usuário | 201 | 409, 422 |
| POST | `/api/auth/token` | Retorna token Bearer | 200 | 401 |
| GET | `/api/me` | Usuário do token | 200 | 401 |
| GET | `/api/tasks?status=&q=` | Lista com resumo | 200 | 401, 422 |
| POST | `/api/tasks` | Cria tarefa | 201 | 401, 422 |
| GET | `/api/tasks/{id}` | Detalha tarefa | 200 | 401, 404 |
| PUT | `/api/tasks/{id}` | Atualiza tarefa | 200 | 401, 404, 422 |
| PATCH | `/api/tasks/{id}/status` | Muda status | 200 | 401, 404, 409, 422 |
| DELETE | `/api/tasks/{id}` | Exclui tarefa | 204 | 401, 404 |

Exemplo:

```bash
curl -X POST localhost:8000/api/auth/register -H "Content-Type: application/json" \
  -d '{"name":"Ana","email":"ana@example.com","password":"senha123"}'

TOKEN=$(curl -s -X POST localhost:8000/api/auth/token -H "Content-Type: application/json" \
  -d '{"email":"ana@example.com","password":"senha123"}' | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

curl -X POST localhost:8000/api/tasks -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" -d '{"title":"Testar API","priority":"high"}'
```

## Seletores para automação

Todos os elementos interativos têm `data-testid`, então no Playwright basta `page.get_by_test_id(...)`:

- Login/cadastro: `input-email`, `input-password`, `login-submit`, `login-error`, `register-submit`, `error-<campo>`
- Lista: `new-task-button`, `task-row`, `task-title`, `task-status`, `task-priority`, `task-overdue`, `summary-<total|todo|in_progress|done|overdue>`
- Filtros: `filter-search`, `filter-status`, `filter-submit`, `filter-clear`, `empty-state`
- Ações por linha: `action-in_progress`, `action-done`, `action-todo`, `action-edit`, `action-delete`
- Formulário: `input-title`, `input-description`, `input-priority`, `input-due_date`, `save-task`, `form-errors`
- Mensagens: `flash-message`, `flash-error`

## Ideias para evoluir o portfólio

- Testes de contrato da API com `schemathesis` a partir do `/openapi.json`
- Complementar os relatórios existentes de `pytest-html` com histórico de tendências (por exemplo, Allure)
- Testes de acessibilidade com `axe-playwright-python`
- Testes de carga com Locust nos endpoints da API
- Trocar o SQLite por PostgreSQL criando só um novo repositório (o domínio não muda)

[Guia de manutenção e qualidade](docs/GUIA-MANUTENCAO.md) — arquitetura, comandos de verificação e checklist de revisão.
