"""Cenários E2E com Playwright + Page Objects.

Rodar: pytest -m e2e            (headless)
       pytest -m e2e --headed   (vendo o navegador)
"""

from datetime import date, timedelta

import pytest
from playwright.sync_api import expect

from tests.e2e.pages.login_page import LoginPage, RegisterPage

pytestmark = pytest.mark.e2e


class TestAuthentication:
    def test_successful_login_shows_user_name(self, logged_in, tasks_page):
        """CT01 - Login válido leva à lista de tarefas com o nome do usuário."""
        expect(tasks_page.user_name).to_have_text(f"Olá, {logged_in['name']}")
        expect(tasks_page.empty_state).to_be_visible()

    def test_login_with_wrong_password(self, page, live_server, new_user, evidence):
        """CT02 - Senha incorreta exibe mensagem genérica de erro."""
        login = LoginPage(page, live_server).open()
        login.email.fill(new_user["email"])
        login.password.fill("senhaErrada1")
        evidence.capture("credenciais-preenchidas")
        login.submit.click()
        expect(login.error).to_have_text("E-mail ou senha inválidos.")

    def test_register_with_weak_password(self, page, live_server, evidence):
        """CT03 - Cadastro com senha fraca é bloqueado com erro no campo."""
        register = RegisterPage(page, live_server).open()
        evidence.capture("formulario-vazio")
        register.register("Ana", "fraca@example.com", "123")
        expect(register.field_error("password")).to_be_visible()

    def test_protected_page_redirects_to_login(self, page, live_server):
        """CT04 - Página protegida redireciona visitante sem sessão para o login."""
        page.goto(f"{live_server}/tasks")
        expect(page).to_have_url(f"{live_server}/login")

    def test_logout(self, logged_in, tasks_page, page, live_server, evidence):
        """CT05 - Logout encerra a sessão e volta ao login."""
        evidence.capture("usuario-logado")
        tasks_page.logout()
        expect(LoginPage(page, live_server).flash).to_have_text("Você saiu do portal.")


class TestTaskManagement:
    def test_create_task(self, logged_in, tasks_page, task_form, evidence):
        """CT06 - Criação de tarefa com prioridade alta aparece como Pendente."""
        tasks_page.click_new_task()
        task_form.fill("Validar boleto", "Fluxo de pagamento", priority="high")
        evidence.capture("formulario-preenchido")
        task_form.save()

        expect(tasks_page.flash).to_have_text("Tarefa criada com sucesso.")
        row = tasks_page.row("Validar boleto")
        expect(row.get_by_test_id("task-priority")).to_have_text("Alta")
        expect(row.get_by_test_id("task-status")).to_have_text("Pendente")
        expect(tasks_page.summary("total")).to_have_text("1")

    @pytest.mark.parametrize(
        ("title", "due_date", "field"),
        [
            ("ab", "", "title"),
            ("Título válido", (date.today() - timedelta(days=1)).isoformat(), "due_date"),
        ],
        ids=["titulo-curto", "data-no-passado"],
    )
    def test_create_task_validation(
        self, logged_in, tasks_page, task_form, evidence, title, due_date, field
    ):
        """CT07 - Título curto ou data no passado impedem salvar a tarefa."""
        tasks_page.click_new_task()
        task_form.fill(title, due_date=due_date).save()

        expect(task_form.errors).to_be_visible()
        expect(task_form.field_error(field)).to_be_visible()

    def test_status_flow_until_done(self, logged_in, tasks_page, task_form, evidence):
        """CT08 - Fluxo de status Pendente, Em andamento e Concluída."""
        tasks_page.click_new_task()
        task_form.fill("Regressivo sinistros").save()
        evidence.capture("pendente")

        tasks_page.change_status("Regressivo sinistros", "in_progress")
        expect(tasks_page.summary("in_progress")).to_have_text("1")
        evidence.capture("em-andamento")

        tasks_page.change_status("Regressivo sinistros", "done")
        row = tasks_page.row("Regressivo sinistros")
        expect(row.get_by_test_id("task-status")).to_have_text("Concluída")
        expect(row.get_by_test_id("action-done")).to_have_count(0)

    def test_edit_task(self, logged_in, tasks_page, task_form, evidence):
        """CT09 - Edição altera título e prioridade da tarefa."""
        tasks_page.click_new_task()
        task_form.fill("Título antigo").save()
        evidence.capture("antes-da-edicao")

        tasks_page.edit("Título antigo")
        expect(task_form.heading).to_have_text("Editar tarefa")
        evidence.capture("formulario-de-edicao")
        task_form.fill("Título novo", priority="low").save()

        expect(tasks_page.flash).to_have_text("Tarefa atualizada com sucesso.")
        expect(tasks_page.row("Título novo")).to_be_visible()

    def test_filter_by_search_and_status(self, logged_in, tasks_page, task_form, evidence):
        """CT10 - Busca, filtro de status e atalho do resumo filtram a lista."""
        for title in ("API de pagamentos", "Tela de sinistros"):
            tasks_page.click_new_task()
            task_form.fill(title).save()
        tasks_page.change_status("Tela de sinistros", "in_progress")
        evidence.capture("lista-completa")

        tasks_page.filter(search="pagamentos")
        expect(tasks_page.rows).to_have_count(1)
        evidence.capture("busca-pagamentos")

        tasks_page.filter(status="in_progress")
        expect(tasks_page.rows).to_have_count(1)
        expect(tasks_page.row("Tela de sinistros")).to_be_visible()
        evidence.capture("filtro-em-andamento")

        tasks_page.open_summary("in_progress")
        expect(tasks_page.rows).to_have_count(1)
        expect(tasks_page.page.get_by_test_id("summary-link-in_progress")).to_have_attribute(
            "aria-current", "page"
        )
        evidence.capture("atalho-do-resumo")

        tasks_page.filter(search="inexistente")
        expect(tasks_page.empty_state).to_contain_text("Nenhuma tarefa encontrada")

    def test_cancel_and_confirm_delete_dialog(self, logged_in, tasks_page, task_form, evidence):
        """CT11 - Exclusão pede confirmação; cancelar mantém e confirmar remove."""
        tasks_page.click_new_task()
        task_form.fill("Apagar depois").save()

        tasks_page.delete("Apagar depois", confirm=False)
        expect(tasks_page.row("Apagar depois")).to_be_visible()
        evidence.capture("exclusao-cancelada")

        tasks_page.delete("Apagar depois", confirm=True)
        expect(tasks_page.flash).to_have_text("Tarefa excluída.")
        expect(tasks_page.rows).to_have_count(0)
