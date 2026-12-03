# УП.04 — День 15. Обновление библиотек и модели: исходное состояние

## Цель занятия
Зафиксировать рабочую версию ИИ-агента, сохранить резервную копию и подготовить обновление одной библиотеки и модели с возможностью возврата.

## Текущая конфигурация проекта по GitHub
- Docker-образ: `my-ai-agent:1.0` (имя задано в `compose.yaml`).
- Базовый образ Python: `python:3.12-slim`.
- SDK GigaChat: `gigachat==0.2.3` (`requirements.txt`).
- Загрузка переменных окружения: `python-dotenv==1.0.1` (`requirements.txt`).
- Модель в `main.py`: `GigaChat-2`.
- Файлы проекта: `main.py`, `requirements.txt`, `compose.yaml`.

Эти значения прочитаны из исходников репозитория. Они не заменяют фактический вывод команд на учебной ВМ.

## 1. Проверка исходного состояния на Ubuntu Server 24.04

Выполнить в одном терминале из каталога проекта:

```bash
cd ~/projects
ls -la
cd ИМЯ_РЕПОЗИТОРИЯ/УП01/AI-Agent
ROOT=$(git rev-parse --show-toplevel)
mkdir -p "$ROOT/УП04/День_15" "$ROOT/УП04/День_16"
sudo docker compose version
sudo docker compose config --quiet
sudo docker compose config --services
git status --short
sudo docker compose build
sudo docker compose run --rm agent
sudo docker compose run --rm --entrypoint python agent -m pip check
```

Перед продолжением выполнить обычный запрос к агенту и завершить его командой `выход`. Если агент не запускается, сначала устранить ошибку и не переходить к обновлению.

## 2. Резервная копия рабочей версии

```bash
BACKUP=$(mktemp -d "$HOME/up04-backup.XXXXXX")
chmod 700 "$BACKUP"
cp requirements.txt "$BACKUP/"
cp main.py "$BACKUP/"
cp compose.yaml "$BACKUP/"
sudo docker image tag my-ai-agent:1.0 my-ai-agent:before-update
git rev-parse HEAD
echo "$BACKUP"
```

В проекте модель указана в `main.py`, поэтому копия `main.py` входит в резервную папку. Если на ВМ модель или дополнительные параметры уже изменены локально, сохранить именно фактические конфигурационные файлы. `.env` можно сохранить только локально в закрытую резервную папку; не публиковать его.

## 3. Фиксация версий до обновления

```bash
sudo docker compose run --rm --entrypoint python agent --version
sudo docker compose run --rm --entrypoint python agent -m pip freeze > "$ROOT/УП04/День_15/versions-before.txt"
sudo docker compose run --rm --entrypoint python agent -m pip list --outdated
cat requirements.txt
```

Проверить `versions-before.txt` перед публикацией: удалить приватные URL, токены и любые секреты, если они попали в вывод. Записать исходную модель `GigaChat-2`. Файл `versions-before.txt` должен быть получен именно на учебной ВМ; заранее сгенерированного или выдуманного списка версий в репозитории нет.

## 4. Обновление одной библиотеки

Выбрать одну реально устаревшую библиотеку по выводу `pip list --outdated`. Сначала проверить доступные версии, например:

```bash
sudo docker compose run --rm --entrypoint python agent -m pip index versions gigachat
```

Затем изменить только выбранную строку в `requirements.txt`, закрепив конкретную доступную версию. Не менять одновременно все зависимости. После изменения:

```bash
sudo docker compose build
sudo docker compose run --rm --entrypoint python agent -m pip check
sudo docker compose run --rm agent
```

Выполнить обычный запрос. Если сборка или запуск не удались, записать ошибку, вернуть `requirements.txt` из `$BACKUP` и пересобрать образ. Не отключать проверку SSL.

## 5. Обновление модели

Текущая модель в исходниках — `GigaChat-2` (`main.py`). Проверить доступные модели через `check_models.py` с действующими учётными данными и свериться с документацией поставщика. Выбрать только модель, доступную конкретному API-аккаунту. После изменения имени модели в фактическом файле:

```bash
sudo docker compose build
sudo docker compose run --rm agent
```

Проверить тот же запрос, который выполнялся до обновления. Записать старое и новое имя модели. Если API отклоняет новую модель, зафиксировать ошибку и вернуть прежнее значение. Не выдавать неудачную попытку за успешное обновление.

## Что приложить к отчёту
- `versions-before.txt` — фактический вывод `pip freeze` до обновления, проверенный на отсутствие секретов.
- Исходное и новое значение выбранной библиотеки.
- Исходное и новое имя модели (только если обновление модели действительно удалось).
- Путь к локальной резервной папке и хеш коммита исходной версии.
- Фактический результат исходной сборки и запуска агента.

## Статус выполнения
<указать после выполнения на учебной ВМ: исходная сборка, запрос к агенту, pip check, резервная копия, версии до обновления, выбранная библиотека и модель. Не отмечать пункты выполненными без вывода команд.>

