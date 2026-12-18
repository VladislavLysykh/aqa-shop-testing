import os
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service


ROOT_DIR = Path(__file__).resolve().parents[1]
BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8080")
SCREENSHOTS_DIR = ROOT_DIR / "artifacts" / "screenshots"


@pytest.fixture
def driver():
    """Подготовка браузера и завершение его работы после теста."""

    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1920,1080")

    if os.getenv("CI") == "true":
        options.add_argument("--headless=new")
        options.add_argument("--disable-dev-shm-usage")

        browser = webdriver.Chrome(options=options)

    else:
        browser_path = (
            Path(os.environ["ProgramFiles"])
            / "Yandex"
            / "YandexBrowser"
            / "Application"
            / "browser.exe"
        )

        driver_path = ROOT_DIR / "drivers" / "yandexdriver.exe"

        options.binary_location = str(browser_path)

        service = Service(str(driver_path))

        browser = webdriver.Chrome(
            service=service,
            options=options
        )

    try:
        browser.get(BASE_URL)
        yield browser
    finally:
        browser.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Сохранение скриншота при падении автотеста."""

    outcome = yield
    report = outcome.get_result()

    if report.when != "call" or not report.failed:
        return

    browser = item.funcargs.get("driver")

    if browser is None:
        return

    try:
        SCREENSHOTS_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        screenshot_path = (
            SCREENSHOTS_DIR / f"{item.name}.png"
        )

        screenshot_path.write_bytes(
            browser.get_screenshot_as_png()
        )

        report.sections.append(
            ("Скриншот", str(screenshot_path))
        )

    except Exception as error:
        report.sections.append(
            ("Ошибка сохранения скриншота", str(error))
        )