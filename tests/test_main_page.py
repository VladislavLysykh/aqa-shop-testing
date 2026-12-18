from pages.payment_page import PaymentPage


def test_main_page_is_displayed(driver):
    """Проверка отображения главной страницы покупки тура."""

    page = PaymentPage(driver)

    assert page.get_page_title() == "Путешествие дня"
    assert page.get_tour_name() == "Марракэш"

    assert page.get_text(page.BUY_BUTTON) == "Купить"
    assert page.get_text(page.CREDIT_BUTTON) == "Купить в кредит"