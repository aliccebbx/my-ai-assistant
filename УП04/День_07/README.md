# День 7. Подготовка проекта и создание Docker-образа

## Цель

Подготовить существующий ИИ-агент по уборке и домашним делам к контейнеризации. Новый агент не создаётся: для работы используется проект из `УП01/AI-Agent`.

## Состав проекта

- `main.py` — точка входа, запуск консольного диалога.
- `prompts.py` — системный промпт агента.
- `requirements.txt` — зависимости: `gigachat==0.2.3`, `python-dotenv==1.0.1`.
- `certs/russian_trusted_root_ca_pem.crt` — сертификат, путь к которому используется в коде.
- `Dockerfile` — инструкция сборки образа.
- `.dockerignore` — исключения из контекста сборки.

В исходном коде используется Python 3.12 совместимый с базовым образом `python:3.12-slim`.

## Dockerfile

В папке агента создан Dockerfile:

```dockerfile
FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "main.py"]
```

- `FROM` выбирает базовый образ Python 3.12.
- `WORKDIR` задаёт рабочую папку контейнера.
- `ENV` включает немедленный вывод сообщений Python.
- `COPY` копирует зависимости и файлы проекта.
- `RUN` устанавливает библиотеки.
- `CMD` запускает консольного агента.

## .dockerignore

Из сборки исключаются:

- виртуальные окружения `.venv/` и `venv/`;
- локальные секреты `.env` и другие варианты `.env.*`;
- каталог Git и кэш Python;
- логи и история диалога;
- файлы закрытых ключей `*.pem`, `*.key`.

Шаблон `.env.example` не исключается. Сертификат с расширением `.crt` оставлен в контексте сборки, так как он используется кодом GigaChat.

## Команды подготовки и сборки

Команды выполняются в Ubuntu Server из каталога `УП01/AI-Agent`:

```bash
pwd
python3 --version
cat requirements.txt
ls -la certs
git check-ignore .env
sudo docker build -t my-ai-agent:1.0 .
sudo docker images my-ai-agent
sudo docker run --rm --entrypoint python my-ai-agent:1.0 --version
```

## Фактический статус

Проверка git check-ignore .env подтвердила, что файл с секретами исключён из Git. Команда sudo docker build -t my-ai-agent:1.0 . завершилась успешно: зависимости gigachat==0.2.3 и python-dotenv==1.0.1 установлены в образ, сертификат скопирован вместе с каталогом certs/. Команда sudo docker images my-ai-agent показывает образ my-ai-agent с тегом 1.0. Проверка Python внутри образа (sudo docker run --rm --entrypoint python my-ai-agent:1.0 --version) вернула версию 3.12, что подтверждает работоспособность базового образа.



## Итог

Docker-образ my-ai-agent:1.0 собран и проверен. Секреты исключены из контекста сборки, сертификат GigaChat сохранён. Следующий шаг — запуск агента в контейнере с передачей настроек через --env-file .env и проведение испытаний (день 8).


