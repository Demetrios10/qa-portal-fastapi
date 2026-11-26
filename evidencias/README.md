# Evidências de teste · QA Portal

## Execução

| Item | Valor |
| --- | --- |
| Data da execução | 26/11/2026 22:33 (UTC) |
| Commit | `f3fb095` |
| Execução no CI | [GitHub Actions](https://github.com/Demetrios10/qa-portal-fastapi/actions/runs/45905480648) |
| Ambiente | Linux · Python 3.12.16 · Chromium headless |

## Resumo

| Camada | Testes | Aprovados | Falhas | Ignorados | Tempo |
| --- | ---: | ---: | ---: | ---: | ---: |
| Unitário | 46 | 46 | 0 | 0 | 0.05s |
| Integração | 4 | 4 | 0 | 0 | 0.03s |
| API e páginas | 22 | 22 | 0 | 0 | 2.37s |
| E2E (Playwright) | 12 | 12 | 0 | 0 | 8.36s |
| **Total** | 84 | 84 | 0 | 0 | 10.80s |

**Resultado:** 84 de 84 testes aprovados (todos aprovados).

## Cenários E2E com capturas

Cada cenário tem uma pasta em [`e2e/`](e2e/) com capturas numeradas das etapas e o estado final da tela.

### CT01 - Login válido leva à lista de tarefas com o nome do usuário.

`test_successful_login_shows_user_name[chromium]` · ✅ Aprovado · 1.13s

**01 · final aprovado**

![final aprovado](e2e/test_successful_login_shows_user_name-chromium/01-final-aprovado.png)

### CT02 - Senha incorreta exibe mensagem genérica de erro.

`test_login_with_wrong_password[chromium]` · ✅ Aprovado · 0.46s

**01 · credenciais preenchidas**

![credenciais preenchidas](e2e/test_login_with_wrong_password-chromium/01-credenciais-preenchidas.png)

**02 · final aprovado**

![final aprovado](e2e/test_login_with_wrong_password-chromium/02-final-aprovado.png)

### CT03 - Cadastro com senha fraca é bloqueado com erro no campo.

`test_register_with_weak_password[chromium]` · ✅ Aprovado · 0.28s

**01 · formulario vazio**

![formulario vazio](e2e/test_register_with_weak_password-chromium/01-formulario-vazio.png)

**02 · final aprovado**

![final aprovado](e2e/test_register_with_weak_password-chromium/02-final-aprovado.png)

### CT04 - Página protegida redireciona visitante sem sessão para o login.

`test_protected_page_redirects_to_login[chromium]` · ✅ Aprovado · 0.13s

**01 · final aprovado**

![final aprovado](e2e/test_protected_page_redirects_to_login-chromium/01-final-aprovado.png)

### CT05 - Logout encerra a sessão e volta ao login.

`test_logout[chromium]` · ✅ Aprovado · 0.59s

**01 · usuario logado**

![usuario logado](e2e/test_logout-chromium/01-usuario-logado.png)

**02 · final aprovado**

![final aprovado](e2e/test_logout-chromium/02-final-aprovado.png)

### CT06 - Criação de tarefa com prioridade alta aparece como Pendente.

`test_create_task[chromium]` · ✅ Aprovado · 0.67s

**01 · formulario preenchido**

![formulario preenchido](e2e/test_create_task-chromium/01-formulario-preenchido.png)

**02 · final aprovado**

![final aprovado](e2e/test_create_task-chromium/02-final-aprovado.png)

### CT07 - Título curto ou data no passado impedem salvar a tarefa.

`test_create_task_validation[chromium-titulo-curto]` · ✅ Aprovado · 0.60s

**01 · final aprovado**

![final aprovado](e2e/test_create_task_validation-chromium-titulo-curto/01-final-aprovado.png)

### CT07 - Título curto ou data no passado impedem salvar a tarefa.

`test_create_task_validation[chromium-data-no-passado]` · ✅ Aprovado · 0.61s

**01 · final aprovado**

![final aprovado](e2e/test_create_task_validation-chromium-data-no-passado/01-final-aprovado.png)

### CT08 - Fluxo de status Pendente, Em andamento e Concluída.

`test_status_flow_until_done[chromium]` · ✅ Aprovado · 0.81s

**01 · pendente**

![pendente](e2e/test_status_flow_until_done-chromium/01-pendente.png)

**02 · em andamento**

![em andamento](e2e/test_status_flow_until_done-chromium/02-em-andamento.png)

**03 · final aprovado**

![final aprovado](e2e/test_status_flow_until_done-chromium/03-final-aprovado.png)

### CT09 - Edição altera título e prioridade da tarefa.

`test_edit_task[chromium]` · ✅ Aprovado · 0.82s

**01 · antes da edicao**

![antes da edicao](e2e/test_edit_task-chromium/01-antes-da-edicao.png)

**02 · formulario de edicao**

![formulario de edicao](e2e/test_edit_task-chromium/02-formulario-de-edicao.png)

**03 · final aprovado**

![final aprovado](e2e/test_edit_task-chromium/03-final-aprovado.png)

### CT10 - Busca, filtro de status e atalho do resumo filtram a lista.

`test_filter_by_search_and_status[chromium]` · ✅ Aprovado · 1.33s

**01 · lista completa**

![lista completa](e2e/test_filter_by_search_and_status-chromium/01-lista-completa.png)

**02 · busca pagamentos**

![busca pagamentos](e2e/test_filter_by_search_and_status-chromium/02-busca-pagamentos.png)

**03 · filtro em andamento**

![filtro em andamento](e2e/test_filter_by_search_and_status-chromium/03-filtro-em-andamento.png)

**04 · atalho do resumo**

![atalho do resumo](e2e/test_filter_by_search_and_status-chromium/04-atalho-do-resumo.png)

**05 · final aprovado**

![final aprovado](e2e/test_filter_by_search_and_status-chromium/05-final-aprovado.png)

### CT11 - Exclusão pede confirmação; cancelar mantém e confirmar remove.

`test_cancel_and_confirm_delete_dialog[chromium]` · ✅ Aprovado · 0.93s

**01 · exclusao cancelada**

![exclusao cancelada](e2e/test_cancel_and_confirm_delete_dialog-chromium/01-exclusao-cancelada.png)

**02 · final aprovado**

![final aprovado](e2e/test_cancel_and_confirm_delete_dialog-chromium/02-final-aprovado.png)

## Testes de unidade, integração e API

### Unitário

| Grupo | Teste | Resultado | Tempo |
| --- | --- | --- | ---: |
| TestPasswordHasher | `test_hash_is_salted_and_verifiable` | ✅ Aprovado | 0.002s |
| TestPasswordHasher | `test_rejects_malformed_hash` | ✅ Aprovado | 0.001s |
| TestTokenSigner | `test_valid_token_returns_user_id` | ✅ Aprovado | 0.001s |
| TestTokenSigner | `test_tampered_token_is_rejected` | ✅ Aprovado | 0.001s |
| TestTokenSigner | `test_token_signed_with_other_key_is_rejected` | ✅ Aprovado | 0.001s |
| TestTokenSigner | `test_expired_token_is_rejected` | ✅ Aprovado | 0.001s |
| TestTaskCreation | `test_new_task_starts_as_todo_and_trims_text` | ✅ Aprovado | 0.001s |
| TestTaskCreation | `test_rejects_title_outside_limits[]` | ✅ Aprovado | 0.001s |
| TestTaskCreation | `test_rejects_title_outside_limits[ab]` | ✅ Aprovado | 0.001s |
| TestTaskCreation | `test_rejects_title_outside_limits[   ab   ]` | ✅ Aprovado | 0.001s |
| TestTaskCreation | `test_rejects_title_outside_limits[title3]` | ✅ Aprovado | 0.001s |
| TestTaskCreation | `test_accepts_title_on_boundaries[abc]` | ✅ Aprovado | 0.001s |
| TestTaskCreation | `test_accepts_title_on_boundaries[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx]` | ✅ Aprovado | 0.001s |
| TestTaskCreation | `test_rejects_description_longer_than_500` | ✅ Aprovado | 0.001s |
| TestTaskCreation | `test_rejects_due_date_in_the_past` | ✅ Aprovado | 0.001s |
| TestTaskCreation | `test_accepts_due_date_today` | ✅ Aprovado | 0.001s |
| TestTaskCreation | `test_reports_all_invalid_fields_at_once` | ✅ Aprovado | 0.001s |
| TestTaskEdition | `test_keeps_existing_past_due_date_when_unchanged` | ✅ Aprovado | 0.001s |
| TestTaskEdition | `test_rejects_changing_due_date_to_the_past` | ✅ Aprovado | 0.001s |
| TestTaskStatusFlow | `test_allowed_transitions[path0-in_progress]` | ✅ Aprovado | 0.001s |
| TestTaskStatusFlow | `test_allowed_transitions[path1-done]` | ✅ Aprovado | 0.001s |
| TestTaskStatusFlow | `test_allowed_transitions[path2-todo]` | ✅ Aprovado | 0.001s |
| TestTaskStatusFlow | `test_allowed_transitions[path3-todo]` | ✅ Aprovado | 0.001s |
| TestTaskStatusFlow | `test_todo_cannot_jump_to_done_or_stay_todo[done]` | ✅ Aprovado | 0.001s |
| TestTaskStatusFlow | `test_todo_cannot_jump_to_done_or_stay_todo[todo]` | ✅ Aprovado | 0.001s |
| TestOverdue | `test_is_overdue_when_due_date_passed_and_not_done` | ✅ Aprovado | 0.001s |
| TestOverdue | `test_done_task_is_never_overdue` | ✅ Aprovado | 0.001s |
| TestOverdue | `test_task_without_due_date_is_never_overdue` | ✅ Aprovado | 0.001s |
| TestRegisterAndAuthenticate | `test_registers_user_with_normalized_email_and_hashed_password` | ✅ Aprovado | 0.001s |
| TestRegisterAndAuthenticate | `test_rejects_duplicated_email_ignoring_case` | ✅ Aprovado | 0.001s |
| TestRegisterAndAuthenticate | `test_rejects_weak_password[curta1]` | ✅ Aprovado | 0.001s |
| TestRegisterAndAuthenticate | `test_rejects_weak_password[somenteletras]` | ✅ Aprovado | 0.001s |
| TestRegisterAndAuthenticate | `test_rejects_weak_password[12345678]` | ✅ Aprovado | 0.001s |
| TestRegisterAndAuthenticate | `test_authenticates_with_valid_credentials` | ✅ Aprovado | 0.001s |
| TestRegisterAndAuthenticate | `test_rejects_invalid_credentials_with_same_error[ana@example.com-errada123]` | ✅ Aprovado | 0.001s |
| TestRegisterAndAuthenticate | `test_rejects_invalid_credentials_with_same_error[ninguem@example.com-senha123]` | ✅ Aprovado | 0.001s |
| TestTaskUseCases | `test_create_and_get_task` | ✅ Aprovado | 0.001s |
| TestTaskUseCases | `test_rejects_invalid_priority` | ✅ Aprovado | 0.001s |
| TestTaskUseCases | `test_user_cannot_access_task_from_another_user` | ✅ Aprovado | 0.001s |
| TestTaskUseCases | `test_update_task` | ✅ Aprovado | 0.001s |
| TestTaskUseCases | `test_change_status_persists` | ✅ Aprovado | 0.001s |
| TestTaskUseCases | `test_delete_task` | ✅ Aprovado | 0.001s |
| TestListTasks | `test_lists_only_owner_tasks_newest_first` | ✅ Aprovado | 0.001s |
| TestListTasks | `test_filters_by_status_and_search` | ✅ Aprovado | 0.001s |
| TestListTasks | `test_filters_only_overdue_tasks` | ✅ Aprovado | 0.001s |
| TestListTasks | `test_summary_counts_all_owner_tasks_regardless_of_filter` | ✅ Aprovado | 0.001s |

### Integração

| Grupo | Teste | Resultado | Tempo |
| --- | --- | --- | ---: |
| test_sqlite_repositories | `test_user_roundtrip` | ✅ Aprovado | 0.007s |
| test_sqlite_repositories | `test_email_is_unique` | ✅ Aprovado | 0.006s |
| test_sqlite_repositories | `test_task_crud_roundtrip` | ✅ Aprovado | 0.010s |
| test_sqlite_repositories | `test_list_by_owner_returns_newest_first` | ✅ Aprovado | 0.008s |

### API e páginas

| Grupo | Teste | Resultado | Tempo |
| --- | --- | --- | ---: |
| test_api | `test_health` | ✅ Aprovado | 0.035s |
| TestAuthApi | `test_register_returns_201_without_password` | ✅ Aprovado | 0.080s |
| TestAuthApi | `test_duplicated_email_returns_409` | ✅ Aprovado | 0.138s |
| TestAuthApi | `test_weak_password_returns_422_with_field_errors` | ✅ Aprovado | 0.027s |
| TestAuthApi | `test_wrong_password_returns_401` | ✅ Aprovado | 0.186s |
| TestAuthApi | `test_protected_endpoint_requires_valid_token[None]` | ✅ Aprovado | 0.029s |
| TestAuthApi | `test_protected_endpoint_requires_valid_token[Bearer invalido]` | ✅ Aprovado | 0.028s |
| TestAuthApi | `test_protected_endpoint_requires_valid_token[Basic abc]` | ✅ Aprovado | 0.028s |
| TestTasksApi | `test_full_task_lifecycle` | ✅ Aprovado | 0.160s |
| TestTasksApi | `test_invalid_transition_returns_409` | ✅ Aprovado | 0.144s |
| TestTasksApi | `test_past_due_date_returns_422` | ✅ Aprovado | 0.139s |
| TestTasksApi | `test_filters_and_summary` | ✅ Aprovado | 0.156s |
| TestTasksApi | `test_user_cannot_see_tasks_of_another_user` | ✅ Aprovado | 0.257s |
| test_web_pages | `test_tasks_page_redirects_anonymous_user_to_login` | ✅ Aprovado | 0.021s |
| test_web_pages | `test_register_shows_error_when_passwords_differ` | ✅ Aprovado | 0.025s |
| test_web_pages | `test_login_with_wrong_password_shows_error` | ✅ Aprovado | 0.017s |
| test_web_pages | `test_create_task_and_see_it_in_list` | ✅ Aprovado | 0.164s |
| test_web_pages | `test_create_task_with_invalid_title_keeps_form_values` | ✅ Aprovado | 0.144s |
| test_web_pages | `test_invalid_transition_shows_flash_error` | ✅ Aprovado | 0.155s |
| test_web_pages | `test_overdue_shortcut_shows_empty_state_when_nothing_is_late` | ✅ Aprovado | 0.148s |
| test_web_pages | `test_edit_page_of_missing_task_returns_404` | ✅ Aprovado | 0.139s |
| test_web_pages | `test_logout_clears_session` | ✅ Aprovado | 0.145s |

## Conteúdo da pasta

| Caminho | Conteúdo |
| --- | --- |
| `relatorios/backend.html` | Relatório HTML do pytest: unitário, integração e API |
| `relatorios/e2e.html` | Relatório HTML do pytest dos cenários E2E |
| `relatorios/*.xml` | Resultados em JUnit XML (usados para gerar este documento) |
| `e2e/<cenário>/` | Capturas de tela numeradas por etapa |

Gerado automaticamente por `scripts/gerar_relatorio_evidencias.py`.
