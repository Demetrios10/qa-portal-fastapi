import re

from playwright.sync_api import Locator, Page


class TasksPage:
    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.url = f"{base_url}/tasks"
        self.flash = page.get_by_test_id("flash-message")
        self.flash_error = page.get_by_test_id("flash-error")
        self.rows = page.get_by_test_id("task-row")
        self.empty_state = page.get_by_test_id("empty-state")
        self.user_name = page.get_by_test_id("user-name")

    def open(self) -> "TasksPage":
        self.page.goto(self.url)
        return self

    def summary(self, key: str) -> Locator:
        """key: total, todo, in_progress, done ou overdue."""
        return self.page.get_by_test_id(f"summary-{key}")

    def row(self, title: str) -> Locator:
        exact_title = re.compile(rf"^\s*{re.escape(title)}\s*$")
        title_cell = self.page.get_by_test_id("task-title").filter(has_text=exact_title)
        return self.rows.filter(has=title_cell)

    def open_summary(self, key: str) -> None:
        """Clica no card de resumo, que funciona como atalho de filtro."""
        self.page.get_by_test_id(f"summary-link-{key}").click()

    def click_new_task(self) -> None:
        self.page.get_by_test_id("new-task-button").click()

    def filter(self, search: str = "", status: str = "") -> None:
        self.page.get_by_test_id("filter-search").fill(search)
        self.page.get_by_test_id("filter-status").select_option(status)
        self.page.get_by_test_id("filter-submit").click()

    def change_status(self, title: str, action: str) -> None:
        """action: in_progress, done ou todo."""
        self.row(title).get_by_test_id(f"action-{action}").click()

    def edit(self, title: str) -> None:
        self.row(title).get_by_test_id("action-edit").click()

    def delete(self, title: str, confirm: bool = True) -> None:
        self.page.once("dialog", lambda dialog: dialog.accept() if confirm else dialog.dismiss())
        self.row(title).get_by_test_id("action-delete").click()

    def logout(self) -> None:
        self.page.get_by_test_id("logout-button").click()


class TaskFormPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.heading = page.get_by_test_id("form-title")
        self.errors = page.get_by_test_id("form-errors")

    def fill(
        self, title: str, description: str = "", priority: str = "medium", due_date: str = ""
    ) -> "TaskFormPage":
        self.page.get_by_test_id("input-title").fill(title)
        self.page.get_by_test_id("input-description").fill(description)
        self.page.get_by_test_id("input-priority").select_option(priority)
        self.page.get_by_test_id("input-due_date").fill(due_date)
        return self

    def save(self) -> None:
        self.page.get_by_test_id("save-task").click()

    def field_error(self, field: str) -> Locator:
        return self.page.get_by_test_id(f"error-{field}")
