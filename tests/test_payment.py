from pages.payment_page import PaymentPage

from data.test_data import (
    APPROVED_CARD,
    DECLINED_CARD,
    SUCCESS_MESSAGE,
    ERROR_MESSAGE,
)


def test_payment_with_approved_card(driver):
    """TC-001. Успешная покупка тура одобренной картой."""

    page = PaymentPage(driver)

    page.open_payment_form()
    page.fill_card_data(APPROVED_CARD)
    page.submit()

    actual_message = page.get_notification_message()

    assert actual_message == SUCCESS_MESSAGE, (
        f"Ожидалось: {SUCCESS_MESSAGE} "
        f"Получено: {actual_message}"
    )


def test_payment_with_declined_card(driver):
    """TC-002. BUG-001. Отказ в оплате отклонённой картой."""

    page = PaymentPage(driver)

    page.open_payment_form()
    page.fill_card_data(DECLINED_CARD)
    page.submit()

    actual_message = page.get_notification_message()

    assert actual_message == ERROR_MESSAGE, (
        f"BUG-001. Ожидалось: {ERROR_MESSAGE} "
        f"Получено: {actual_message}"
    )