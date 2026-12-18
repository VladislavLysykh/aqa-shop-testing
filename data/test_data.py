from datetime import date


# Тестовые банковские карты
APPROVED_CARD = "4444444444444441"
DECLINED_CARD = "4444444444444442"

# Остальные реквизиты карты
VALID_MONTH = "06"
VALID_YEAR = str(date.today().year + 1)[-2:]
VALID_HOLDER = "IVAN IVANOV"
VALID_CVC = "123"

# Ожидаемые сообщения приложения
SUCCESS_MESSAGE = "Операция одобрена Банком."
ERROR_MESSAGE = "Ошибка! Банк отказал в проведении операции."