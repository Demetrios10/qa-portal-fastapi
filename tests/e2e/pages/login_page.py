from playwright.sync_api import Locator, Page


class LoginPage:
    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.url = f"{base_url}/login"
        self.email = page.get_by_test_id("input-email")
        self.password = page.get_by_test_id("input-password")
        self.submit = page.get_by_test_id("login-submit")
        self.error: Locator = page.get_by_test_id("login-error")
        self.flash: Locator = page.get_by_test_id("flash-message")

    def open(self) -> "LoginPage":
        self.page.goto(self.url)
        return self

    def login(self, email: str, password: str) -> None:
        self.email.fill(email)
        self.password.fill(password)
        self.submit.click()


class RegisterPage:
    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.url = f"{base_url}/register"

    def open(self) -> "RegisterPage":
        self.page.goto(self.url)
        return self

    def register(self, name: str, email: str, password: str, confirmation: str | None = None):
        self.page.get_by_test_id("input-name").fill(name)
        self.page.get_by_test_id("input-email").fill(email)
        self.page.get_by_test_id("input-password").fill(password)
        self.page.get_by_test_id("input-password_confirmation").fill(confirmation or password)
        self.page.get_by_test_id("register-submit").click()

    def field_error(self, field: str) -> Locator:
        return self.page.get_by_test_id(f"error-{field}")
