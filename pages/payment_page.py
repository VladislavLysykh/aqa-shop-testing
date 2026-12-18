from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from data.test_data import (
    VALID_MONTH,
    VALID_YEAR,
    VALID_HOLDER,
    VALID_CVC,
)


class PaymentPage(BasePage):
    """Страница приобретения туристического тура."""

    # Заголовки страницы
    PAGE_TITLE = (
        By.CSS_SELECTOR,
        "h2.heading"
    )

    TOUR_NAME = (
        By.CSS_SELECTOR,
        "h3.heading"
    )

    # Кнопки выбора способа покупки
    BUY_BUTTON = (
        By.CSS_SELECTOR,
        "button.button:not(.button_view_extra)"
    )

    CREDIT_BUTTON = (
        By.CSS_SELECTOR,
        "button.button_view_extra"
    )

    # Поля банковской карты
    CARD_NUMBER = (
        By.CSS_SELECTOR,
        "form input[placeholder='0000 0000 0000 0000']"
    )

    MONTH = (
        By.CSS_SELECTOR,
        "form input[placeholder='08']"
    )

    YEAR = (
        By.CSS_SELECTOR,
        "form input[placeholder='22']"
    )

    HOLDER = (
        By.CSS_SELECTOR,
        "form input:not([placeholder])"
    )

    CVC = (
        By.CSS_SELECTOR,
        "form input[placeholder='999']"
    )

    SUBMIT_BUTTON = (
        By.CSS_SELECTOR,
        "form button.button"
    )

    # Уведомления приложения
    SUCCESS_NOTIFICATION = (
        By.CSS_SELECTOR,
        ".notification_status_ok"
    )

    ERROR_NOTIFICATION = (
        By.CSS_SELECTOR,
        ".notification_status_error"
    )

    MESSAGE_CONTENT = (
        By.CSS_SELECTOR,
        ".notification__content"
    )

    def get_page_title(self):
        return self.get_text(self.PAGE_TITLE)

    def get_tour_name(self):
        return self.get_text(self.TOUR_NAME)

    def open_payment_form(self):
        """Открытие формы оплаты банковской картой."""
        self.click(self.BUY_BUTTON)
        self.find(self.CARD_NUMBER)

    def open_credit_form(self):
        """Открытие формы покупки в кредит."""
        self.click(self.CREDIT_BUTTON)
        self.find(self.CARD_NUMBER)

    def fill_card_data(
        self,
        card_number,
        month=VALID_MONTH,
        year=VALID_YEAR,
        holder=VALID_HOLDER,
        cvc=VALID_CVC,
    ):
        """Заполнение реквизитов банковской карты."""
        self.fill(self.CARD_NUMBER, card_number)
        self.fill(self.MONTH, month)
        self.fill(self.YEAR, year)
        self.fill(self.HOLDER, holder)
        self.fill(self.CVC, cvc)

    def submit(self):
        """Отправка заполненной формы."""
        self.click(self.SUBMIT_BUTTON)

    def get_notification_message(self):
        """Получение текста видимого уведомления."""

        def visible_notification(driver):
            for locator in (
                self.SUCCESS_NOTIFICATION,
                self.ERROR_NOTIFICATION,
            ):
                for notification in driver.find_elements(*locator):
                    if notification.is_displayed():
                        message = notification.find_element(
                            *self.MESSAGE_CONTENT
                        ).text.strip()

                        if message:
                            return message

            return False

        return self.wait.until(
            visible_notification,
            message="Уведомление о результате операции не появилось"
        )