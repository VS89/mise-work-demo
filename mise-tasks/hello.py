"""Цель таски hello. Аргументы usage-спеки mise передаёт через env: usage_name, usage_shout."""

import os

name = os.environ.get("usage_name", "мир")
text = f"привет, {name}!"
if os.environ.get("usage_shout") in ("true", "1"):
    text = text.upper()
print(text)
