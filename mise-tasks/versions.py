"""Печатает версии всех инструментов тулчейна — одинаковых на любой платформе.

Бинари резолвятся через `mise which`, а не через PATH: так видно именно те
версии, которые запинил mise, даже если в системе стоят такие же из Homebrew.
"""

import subprocess

TOOLS = [
    ("python", ["--version"]),
    ("poetry", ["--version"]),
    ("jq", ["--version"]),
    ("glab", ["--version"]),
    ("prek", ["--version"]),
    ("ruff", ["--version"]),
    ("allurectl", ["--version"]),
    ("black", ["--version"]),
]

for name, args in TOOLS:
    which = subprocess.run(["mise", "which", name], capture_output=True, text=True, check=False)
    binary = which.stdout.strip() or name
    result = subprocess.run([binary, *args], capture_output=True, text=True, check=False)
    output = (result.stdout or result.stderr).strip().splitlines()
    print(f"{name:10} {output[0] if output else 'НЕ НАЙДЕН'}")
