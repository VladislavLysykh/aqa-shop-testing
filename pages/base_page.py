from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class BasePage:
    """Базовый класс для взаимодействия со страницами приложения."""

    def __init__(self, driver, timeout=15):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def find(self, locator):
        """Ожидание появления видимого элемента."""
        return self.wait.until(
            EC.visibility_of_element_located(locator)
        )

    def click(self, locator):
        """Ожидание доступности элемента и нажатие."""
        self.wait.until(
            EC.element_to_be_clickable(locator)
        ).click()

    def fill(self, locator, value):
        """Очистка и заполнение поля ввода."""
        element = self.find(locator)
        element.clear()
        element.send_keys(value)

    def get_text(self, locator):
        """Получение текста элемента."""
        return self.find(locator).text.strip()