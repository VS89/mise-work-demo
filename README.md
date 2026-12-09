# mise-demo: один тулчейн на macOS, Windows и Ubuntu

Демо-проект для показа [mise](https://mise.jdx.dev): версии инструментов,
переменные окружения, хуки и команды проекта описаны в одном `mise.toml`
и одинаково работают на трёх ОС. Синтетика — корпоративного кода здесь нет.

Доказательство кроссплатформенности — GitHub Actions: матрица
`ubuntu-latest / macos-latest / windows-latest` гоняет одни и те же команды
(`.github/workflows/demo.yml`).

## Быстрый старт (предполагаем, что mise уже установлен)

```sh
mise install     # ставит весь тулчейн из mise.toml (версии запинены в mise.lock)
mise run setup   # venv + зависимости + git-хуки
mise run test    # проверка, что всё работает
```

PowerShell — те же команды, без изменений.

## Сценарий демо

### 1. Инструменты ([tools] в mise.toml)

| Инструмент | Зачем |
|---|---|
| python | интерпретатор проекта |
| poetry | зависимости |
| jq | разбор JSON (агент, отладка API) |
| glab | CLI GitLab (агент, MR из терминала) |
| prek | git-хуки, drop-in замена pre-commit |
| ruff | линтер/форматтер — standalone-бинарь через mise, а не пакет в venv |
| allurectl | пример установки бинаря напрямую из GitHub Releases |
| black (pipx) | пример другого backend'а: инструмент ставится через pipx в свой venv, а не бинарём |

Показ: `mise run versions` — печатает версии всех инструментов. Бинари
резолвятся через `mise which`, поэтому видно именно запиненные версии,
даже если в системе стоят такие же из Homebrew.

### 2. Хуки и .env

- `[hooks] enter` срабатывает при входе в каталог (в шелле с `mise activate`)
  и вызывает таску `check-env`: если `.env` нет — напоминает создать.
- `[env] _.file` подхватывает `.env` в окружение любого процесса в каталоге.

Показ:
```sh
rm .env; cd ..; cd mise-demo-win-mac-ub   # хук: «нет .env — выполни cp .env.example .env»
cp .env.example .env
mise run stand-info                        # GREETING: привет из .env
```

Хук `enter` срабатывает только в интерактивном шелле с `mise activate` — и
работает одинаково на macOS (zsh/bash) и Windows (PowerShell). В CI интерактивного
шелла нет, поэтому хук там показан через свою же таску: шаги «Хук enter, .env нет»
и «.env есть — молчит» в `.github/workflows/demo.yml`. Таска `check-env` умеет в
обе ОС: у неё есть `run` (unix) и `run_windows` (cmd).

### 3. mise-tasks — отдельные скрипты

Длинные скрипты живут в `mise-tasks/` (versions.py, stand_info.py, hello.py),
таски в `mise.toml` их вызывают. Python вместо bash — чтобы работало и на Windows.

### 4. mise.lock — фиксация версий

`settings.lockfile = true` + `lockfile_platforms = ["macos-arm64", "linux-x64", "windows-x64"]`:
`mise lock` резолвит и пинит бинари (url + checksum) под все платформы команды.
Обновление: поменял версию в `mise.toml` → `mise lock` → коммит.

### 5. prek / pre-commit: контроль версий

- Версия самого **prek** запинена в `mise.toml` + `mise.lock` — у всей команды одинаковая.
- Версии **хуков** запинены в `.pre-commit-config.yaml` (`rev`) — обновление: `prek autoupdate`.
- Хук `ruff` объявлен `language: system` — использует бинарь из mise,
  а не качает своё окружение.

Показ: `git add -A && prek run --all-files`.

### 6. Конфиги под стейджинги

`mise.staging-2.toml` / `mise.staging-3.toml` переопределяют `[env]`
базового конфига. Активация — переменная `MISE_ENV`:

```sh
mise run stand-info                       # STAND: local
MISE_ENV=staging-2 mise run stand-info    # STAND: staging-2, API_URL: ...
# PowerShell: $env:MISE_ENV="staging-2"; mise run stand-info
```

В CI переменная передаётся через `env:` на уровне шага — одна команда
`mise run stand-info` для всех трёх ОС (шаги «Конфиг стенда staging-2/3» в workflow).

### 7. Виртуальное окружение python

`mise run setup` создаёт `.venv` в проекте (`virtualenvs.in-project`),
а `[env] _.path = [".venv/bin", ".venv/Scripts"]` кладёт его в PATH:
голые `python` / `pytest` работают без `poetry run` и без ручной активации.
`.venv/bin` — unix, `.venv/Scripts` — windows; лишний путь безвреден.

### 8. settings

В проекте используются `lockfile` и `lockfile_platforms` (см. п. 4).
Полный список настроек: `mise settings ls` / https://mise.jdx.dev/configuration/settings.html

### 9. Таски: список, help, автодополнение

```sh
mise tasks                 # список тасок с описаниями
mise run hello --help      # help из usage-спеки (аргументы, флаги)
mise run hello Валентин --shout
```

Usage-спека таски (`usage = '''...'''`) даёт `--help`, валидацию аргументов
и автодополнение в шелле (после `mise activate`). Валидация честная:
`mise run hello Вася лишний` падает с «unexpected word» — шаг в workflow
показывает это как ожидаемое поведение.

### 10. Мета-таски: depends

`mise run all` запускает `lint` и `test` параллельно через `depends = [...]`.
Таски складываются как compose-юниты, а не копипастой shell-цепочек.

### 11. Личные оверрайды: mise.local.toml

Файл `mise.local.toml` лежит рядом с `mise.toml`, грузится последним
и добавлен в `.gitignore`. Разработчик может перебить любую настройку
у себя, не трогая репу — например, сесть на другую версию prek:

```toml
[tools]
prek = "0.4.14"
```

Показ: `mise install prek && mise which prek` — активной становится
0.4.14 вместо запиненной в репе 0.6.0. В CI это воспроизводится шагом
«Личный оверрайд» (файл создаётся и удаляется прямо в прогоне).

### 12. Обновление версий: mise outdated / mise upgrade

`mise outdated` показывает, что у инструментов из lockfile вышли новые версии
(шаг в CI). `mise upgrade` переписывает `mise.lock`, diff которого коммитится
вместе с изменением спецификатора в `mise.toml`.

### 13. mise doctor

`mise doctor` — самодиагностика: версия mise, активные конфиги, статус shims.
В CI это шаг «Диагностика окружения» — раннер отчитывается, что и откуда взял.

### 14. Запуск как у разработчика, в его шелле

Синтаксис передачи переменной перед командой — разный у bash и PowerShell,
и CI это воспроизводит шагами с `shell: bash` и `shell: pwsh`:

```sh
# macOS/Linux
MISE_ENV=staging-2 mise run stand-info
```

```powershell
# Windows (PowerShell не умеет префикс VAR=val)
$env:MISE_ENV = "staging-2"; mise run stand-info
```

## CI-матрица

Пуш в GitHub → Actions гоняет на трёх ОС параллельно: хуки, конфиги стендов,
локальный синтаксис двух шеллов, личные оверрайды, doctor, outdated,
валидацию usage-спеки, setup, `all` (lint+test) и versions. Три зелёных джоба —
наглядное доказательство, что тулчейн воспроизводится везде.
Hosted-раннеры: windows и ubuntu — x64, macos — arm64.

mise-action кэширует установленные инструменты: второй прогон подряд бьёт
в кэш и проходит заметно быстрее первого (сравни длительность шага
«Install mise» в двух соседних прогонах).
