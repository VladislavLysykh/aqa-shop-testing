import json
import random
import string
from uuid import UUID
from selenium.webdriver.support.ui import WebDriverWait

from data.test_data import APPROVED_CARD, SUCCESS_MESSAGE
from pages.payment_page import PaymentPage
from utils.docker_helper import get_gate_logs, execute_sql


def generate_holder():
    """Генерация уникального имени владельца тестовой карты."""

    suffix = "".join(
        random.choices(string.ascii_uppercase, k=8)
    )

    return f"IVAN {suffix}"


def find_gate_request(holder):
    """Поиск банковского запроса конкретного теста."""

    logs = get_gate_logs()

    for line in reversed(logs.splitlines()):
        if "Incoming request: " not in line:
            continue

        request = line.split("Incoming request: ", 1)[1]
        endpoint, body = request.split(" ", 1)

        data = json.loads(body)

        if data.get("holder") == holder:
            return endpoint

    return False


def test_credit_request_sent_to_credit_gate(driver):
    """BUG-003. Проверка маршрутизации кредитной заявки."""

    page = PaymentPage(driver)
    holder = generate_holder()

    page.open_credit_form()
    page.fill_card_data(
        APPROVED_CARD,
        holder=holder
    )
    page.submit()

    actual_message = page.get_notification_message()
    assert actual_message == SUCCESS_MESSAGE

    actual_endpoint = WebDriverWait(
        driver, 15, poll_frequency=1
    ).until(
        lambda _: find_gate_request(holder),
        message="Запрос теста отсутствует в журнале шлюза"
    )

    assert actual_endpoint == "/credit", (
        "BUG-003. Кредитная заявка направлена "
        f"в {actual_endpoint} вместо /credit"
    )


def test_credit_order_saved_correctly(driver):
    """BUG-004. Проверка связи заказа с кредитной операцией."""

    page = PaymentPage(driver)

    previous_credits = {
        row[0] for row in execute_sql(
            "SELECT bank_id FROM credit_request_entity "
            "WHERE bank_id IS NOT NULL;"
        )
    }

    page.open_credit_form()
    page.fill_card_data(APPROVED_CARD)
    page.submit()

    actual_message = page.get_notification_message()
    assert actual_message == SUCCESS_MESSAGE

    def find_new_credit(_):
        credits = execute_sql(
            "SELECT bank_id FROM credit_request_entity "
            "WHERE status = 'APPROVED' "
            "AND bank_id IS NOT NULL;"
        )

        new_credits = [
            row[0] for row in credits
            if row[0] not in previous_credits
        ]

        if len(new_credits) > 1:
            raise RuntimeError(
                "Обнаружено несколько новых кредитов. "
                "Невозможно однозначно определить операцию теста."
            )

        return new_credits[0] if new_credits else False

    wait = WebDriverWait(driver, 15, poll_frequency=1)

    bank_id = wait.until(
        find_new_credit,
        message="Новая кредитная операция не найдена в БД"
    )

    

    bank_id = str(UUID(bank_id))

    query = (
        "SELECT credit_id, payment_id "
        "FROM order_entity "
        f"WHERE credit_id = '{bank_id}' "
        f"OR payment_id = '{bank_id}';"
    )

    orders = wait.until(
        lambda _: execute_sql(query),
        message="Заказ кредитной операции не найден"
    )

    assert len(orders) == 1, (
        f"Ожидался один заказ, найдено: {len(orders)}"
    )

    credit_id, payment_id = orders[0]

    assert credit_id == bank_id and payment_id == "NULL", (
        "BUG-004. Неправильное сохранение кредитной операции. "
        f"Ожидалось: credit_id={bank_id}, payment_id=NULL. "
        f"Получено: credit_id={credit_id}, payment_id={payment_id}"
    )