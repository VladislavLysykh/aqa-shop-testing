import subprocess
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]


def run_docker_command(*args):
    """Выполнение команды Docker Compose."""

    result = subprocess.run(
        ["docker", "compose", *args],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"Ошибка Docker Compose: {result.stderr}"
        )

    return result.stdout.strip()


def get_gate_logs():
    """Получение журнала банковского эмулятора."""

    return run_docker_command(
        "logs",
        "--no-color",
        "--no-log-prefix",
        "gate-simulator"
    )


def execute_sql(query):
    """Выполнение SQL-запроса в контейнере MySQL."""

    output = run_docker_command(
        "exec",
        "-T",
        "db",
        "mysql",
        "-uapp",
        "-ppass",
        "-D",
        "app",
        "--batch",
        "--skip-column-names",
        "-e",
        query
    )

    if not output:
        return []

    return [
        row.split("\t")
        for row in output.splitlines()
    ]