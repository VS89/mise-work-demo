"""Показывает платформу и переменные активного конфига стенда (MISE_ENV)."""

import os
import platform

print(f"ОС:       {platform.system()} {platform.machine()}")
print(f"MISE_ENV: {os.environ.get('MISE_ENV', '— (базовый mise.toml)')}")
print(f"STAND:    {os.environ.get('STAND')}")
print(f"API_URL:  {os.environ.get('API_URL', '—')}")
print(f"GREETING: {os.environ.get('DEMO_GREETING', '— (нет .env)')}")
