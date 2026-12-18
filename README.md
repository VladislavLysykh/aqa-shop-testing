# AQA Shop — тестирование покупки тура

Итоговый проект по дисциплине «Тестирование программного обеспечения». Проверены два способа покупки тура — оплата банковской картой и оформление кредита. Тесты сопоставляют уведомления в браузере с запросами к банковскому эмулятору и записями в MySQL.

**Результат [контрольного запуска GitHub Actions](https://github.com/VladislavLysykh/aqa-shop-testing/actions/runs/50375255058) — 4 failed, 2 passed.** Четыре проверки воспроизвели три зарегистрированных дефекта. Два сценария с отклонённой картой выявили одну и ту же ошибку. Статус сборки `Failed` соответствует условиям задания.

## Баг-репорты и покрытие

| GitHub Issue | Что проверяет тест | Фактический результат |
|---|---|---|
| [#1 · BUG-001](https://github.com/VladislavLysykh/aqa-shop-testing/issues/1) | Уведомление при отказе банка в оплате и в кредите | В обоих случаях пользователь видит одобрение при статусе `DECLINED` |
| [#2 · BUG-003](https://github.com/VladislavLysykh/aqa-shop-testing/issues/2) | Маршрут кредитной заявки в журнале эмулятора | Сервер отправляет заявку на `/payment` вместо `/credit` |
| [#3 · BUG-004](https://github.com/VladislavLysykh/aqa-shop-testing/issues/3) | Связь заказа с кредитной операцией в MySQL | В `order_entity` идентификатор кредита записан в `payment_id`, а `credit_id` равен `NULL` |

При ручном тестировании для обоих способов покупки использовались карты со статусами `APPROVED` и `DECLINED`, а также номер, отсутствующий в эмуляторе. В автоматизированный набор вошли проверки трёх опубликованных дефектов и два контрольных сценария.

## Локальный запуск на Windows

Команды выполняются в PowerShell. Потребуются Git, Docker Desktop с Docker Compose, Python 3.14 и учебный архив `final_hw_service.zip` с платформы курса. Для браузерных тестов можно использовать Яндекс Браузер с совместимым драйвером или Google Chrome в фоновом режиме.

### 1. Подготовить файлы сервиса

```powershell
git clone https://github.com/VladislavLysykh/aqa-shop-testing.git
Set-Location .\aqa-shop-testing
```

Исходный сервис хранится отдельно от публичного репозитория. Если архив находится в папке загрузок, распакуйте его в корень проекта. При другом расположении измените путь к архиву.

```powershell
Expand-Archive -LiteralPath "$HOME\Downloads\final_hw_service.zip" -DestinationPath .
```

Проверьте расположение файлов. Сохраните имеющийся в репозитории `gate-simulator/Dockerfile`.

```text
aqa-shop-testing/
├── aqa-shop.jar
├── application.properties
├── docker-compose.yml
└── gate-simulator/
    ├── Dockerfile
    ├── app.js
    ├── data.json
    ├── package.json
    └── package-lock.json
```

### 2. Запустить приложение

Запустите Docker Desktop, затем выполните команды из корня проекта.

```powershell
docker compose config --quiet
docker compose up -d --build
docker compose ps
```

| Сервис | Назначение | Адрес |
|---|---|---|
| `app` | Веб-приложение на Java и Spring Boot | http://127.0.0.1:8080 |
| `gate-simulator` | Эмулятор банка на Node.js | Порт 9999, маршруты `/payment` и `/credit` |
| `db` | MySQL 8.0 | `db:3306` внутри сети Docker Compose |

Дождитесь статуса `healthy` у базы данных и эмулятора. Откройте [страницу покупки тура](http://127.0.0.1:8080) и убедитесь, что появились кнопки «Купить» и «Купить в кредит». Если страница ещё недоступна, проверьте журнал командой `docker compose logs app --tail=80`.

### 3. Установить зависимости

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

В проекте зафиксированы Pytest 9.2.0 и Selenium 4.55.0. Команды вызывают интерпретатор виртуального окружения напрямую, поэтому активация через PowerShell не требуется.

### 4. Выбрать браузер и запустить тесты

Выполните **один** из вариантов ниже. Пока выполняются тесты, не оформляйте другие заявки на том же стенде. Проверка BUG-004 определяет новую кредитную операцию по изменению состава записей в базе.

**Вариант A. Яндекс Браузер с отображением окна**

Фикстура ожидает браузер по пути `C:\Program Files\Yandex\YandexBrowser\Application\browser.exe`. Поместите совместимый драйвер Windows в `drivers\yandexdriver.exe`. В локальном прогоне использованы Яндекс Браузер 26.11.1.1152 и драйвер 154.0.8037.98.

```powershell
Remove-Item Env:CI -ErrorAction SilentlyContinue
.\drivers\yandexdriver.exe --version
.\.venv\Scripts\python.exe -m pytest -v
```

**Вариант B. Google Chrome без отображения окна**

Установите Google Chrome. При первом запуске Selenium может потребоваться доступ к интернету для получения драйвера. Этот режим также используется в GitHub Actions.

```powershell
$env:CI = "true"
.\.venv\Scripts\python.exe -m pytest -v
```

Переменная `CI` действует в текущем сеансе PowerShell. Чтобы вернуться к Яндекс Браузеру, выполните `Remove-Item Env:CI`.

### 5. Посмотреть результаты и остановить стенд

- `artifacts/test-results.xml` — отчёт Pytest в формате JUnit XML.
- `artifacts/screenshots/` — снимки браузера при падении тестов. Для BUG-003 и BUG-004 ключевые сведения о маршруте и полях БД содержатся в сообщениях проверок.

Сохраните нужные результаты до следующего запуска. Одноимённые файлы могут быть перезаписаны. После завершения проверок остановите контейнеры.

```powershell
docker compose down
```

Приложение использует режим Hibernate `create-drop`. При остановке приложения таблицы могут быть удалены.

## Сценарии автотестов

| Тест | Проверка | Контрольный прогон |
|---|---|---|
| `test_main_page_is_displayed` | Заголовок, название тура и кнопки выбора | PASSED |
| `test_payment_with_approved_card` | Успешная оплата | PASSED |
| `test_payment_with_declined_card` | Отказ в оплате, BUG-001 | FAILED |
| `test_credit_with_declined_card` | Отказ в кредите, BUG-001 | FAILED |
| `test_credit_request_sent_to_credit_gate` | Маршрут кредитной заявки, BUG-003 | FAILED |
| `test_credit_order_saved_correctly` | Поля заказа в MySQL, BUG-004 | FAILED |

Для повторного запуска только интеграционных проверок при работающем стенде выполните следующую команду.

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_integration.py -v
```

### Тестовые данные

Используйте только учебные реквизиты. Эмулятор выводит содержимое запросов в журнал.

| Номер карты | Ответ эмулятора |
|---|---|
| `4444 4444 4444 4441` | APPROVED |
| `4444 4444 4444 4442` | DECLINED |
| `4444 4444 4444 4443` | HTTP 400, номер отсутствует в эмуляторе |

Автотесты используют месяц `06`, следующий календарный год и CVC `123`. Для проверки маршрута генерируется уникальное имя владельца, по которому тест находит запрос в журнале.

## GitHub Actions

[Конфигурация workflow](.github/workflows/ci.yml) запускается при push в ветку `main` и вручную через [Actions](https://github.com/VladislavLysykh/aqa-shop-testing/actions). На Ubuntu запускаются сервисы Docker Compose. После проверки доступности приложения Pytest выполняет тесты в Google Chrome.

Для получения сервиса из закрытого репозитория workflow использует секрет `SERVICE_REPO_TOKEN` с правом чтения содержимого. При запуске в собственной копии репозитория требуется настроить доступ к своей копии сервиса и указать её адрес в шаге загрузки. Для локального запуска достаточно учебного архива.

Чтобы изучить падения, откройте запуск в Actions, выберите задание **Pytest and Selenium** и раскройте **Run automated tests**. Архив **aqa-shop-test-results** доступен в разделе **Artifacts** на странице запуска в течение 14 дней. После выполнения тестов workflow останавливает контейнеры и сохраняет статус завершения Pytest.

| Окружение | Версия Python | Результат | Время Pytest |
|---|---|---|---|
| Windows 10, Яндекс Браузер | 3.14.5 | 4 failed, 2 passed | 48,57 с |
| Ubuntu, Google Chrome | 3.14.10 | 4 failed, 2 passed | 37,60 с |

В обоих прогонах четыре проверки завершились с `AssertionError` по трём указанным дефектам. Если выполнение остановилось до запуска Pytest, проверьте доступ к сервису, запуск контейнеров и готовность приложения.

## Структура кода

| Путь | Назначение |
|---|---|
| [data/test_data.py](data/test_data.py) | Тестовые карты, срок действия и ожидаемые сообщения |
| [pages/](pages/) | Page Object Model, CSS-селекторы и явные ожидания WebDriverWait |
| [tests/conftest.py](tests/conftest.py) | Настройка браузера и сохранение скриншотов |
| [tests/](tests/) | Проверки главной страницы, оплаты, кредита и интеграций |
| [utils/docker_helper.py](utils/docker_helper.py) | Чтение журнала эмулятора и выполнение SQL через Docker Compose |
| [pytest.ini](pytest.ini) | Параметры запуска и формирование отчёта |
