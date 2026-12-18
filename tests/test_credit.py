from pages.payment_page import PaymentPage

from data.test_data import (
    DECLINED_CARD,
    ERROR_MESSAGE,
)


def test_credit_with_declined_card(driver):
    """TC-004. BUG-001. Отказ в кредите по отклонённой карте."""

    page = PaymentPage(driver)

    page.open_credit_form()
    page.fill_card_data(DECLINED_CARD)
    page.submit()

    actual_message = page.get_notification_message()

    assert actual_message == ERROR_MESSAGE, (
        f"BUG-001. Ожидалось: {ERROR_MESSAGE} "
        f"Получено: {actual_message}"
    )