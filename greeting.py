"""Код-пример: линт и тесты гоняются одинаково на всех ОС."""

import os


def greeting() -> str:
    """Приветствие с именем из .env и активным стендом из mise-конфига."""
    name = os.environ.get("DEMO_GREETING", "привет")
    stand = os.environ.get("STAND", "local")
    return f"{name}! Стенд: {stand}"
