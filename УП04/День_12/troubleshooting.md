# Диагностика и устранение неисправностей

| Симптом | Возможная причина | Команда проверки | Действие | Ожидаемый результат |
|---|---|---|---|---|
| Docker не запущен или `Cannot connect to daemon` | Служба Docker остановлена | `sudo systemctl status docker --no-pager` | `sudo systemctl start docker` | Служба переходит в состояние active (running) |
| `env file not found` | В папке агента отсутствует локальный .env | `ls -la .env .env.example` | `cp .env.example .env`, затем заполнить его локально и выполнить `chmod 600 .env` | Compose находит файл окружения; секреты не публикуются |
| `SSL certificate verify failed` | Неверный путь к сертификату или проблема доверия сертификату | `ls -l certs/russian_trusted_root_ca_pem.crt` | Проверить наличие сертификата и путь `certs/russian_trusted_root_ca_pem.crt` в коде и образе | Сертификат доступен; SSL-проверка остаётся включённой |
| `401 Unauthorized` | Неверные или просроченные учётные данные, неправильный scope | Проверить наличие переменных в локальном .env, не выводя их значения | Проверить актуальность ключа и значение scope через доверенный источник GigaChat | API принимает корректные учётные данные |
| `ModuleNotFoundError` | Зависимость отсутствует в образе или не указана в requirements.txt | `cat requirements.txt`; `sudo docker compose run --rm --no-deps --entrypoint python agent -m pip check` | Добавить необходимую библиотеку в requirements.txt и пересобрать образ | Зависимости установлены, импорт проходит |
| Ошибка YAML или `invalid type` | Неверные отступы или тип значения в compose.yaml | `sudo docker compose config --quiet` | Исправить структуру YAML, использовать пробелы и корректные типы | Проверка конфигурации завершается без ошибки |
| `no configuration file provided` | Команда запущена не из каталога с compose.yaml | `pwd`; `ls -la` | Перейти в `УП01/AI-Agent` | Compose находит compose.yaml |

## Общие правила

1. Сначала фиксируйте полный текст ошибки, не включая секреты.
2. Проверяйте текущую рабочую папку и наличие нужных файлов.
3. После изменения исходников, Dockerfile или зависимостей пересобирайте образ командой `sudo docker compose build`.
4. После изменения только .env достаточно запустить контейнер заново.
5. Не отключайте SSL-проверку и не публикуйте API-ключи.
