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
и автодополнение в шелле (после `mise activate`).

## CI-матрица

Пуш в GitHub → Actions гоняет `setup → lint → test → versions` на трёх ОС
параллельно. Три зелёных джоба — наглядное доказательство, что тулчейн
воспроизводится везде. Hosted-раннеры: windows и ubuntu — x64, macos — arm64.
