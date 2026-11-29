# Установка и проверка Docker Engine

## Назначение

Docker Engine используется для запуска приложений в изолированных контейнерах. В ходе практической работы проверялась работа Docker на Ubuntu Server 24.04 и запуск учебных контейнеров `hello-world` и `nginx:alpine`.

## Установка

В методических указаниях предусмотрена установка из официального APT-репозитория Docker. Основные команды установки:

```bash
sudo apt update
sudo apt install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
```

После добавления официального репозитория выполняется установка компонентов:

```bash
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

## Результат проверки

По приложенным скриншотам подтверждено, что Docker Engine установлен и работает:

- команда `sudo docker run hello-world` успешно запустила тестовый контейнер;
- Docker загрузил и запустил образ `hello-world`;
- образ `nginx:alpine` был загружен и запущен;
- веб-сервер nginx отвечал на HTTP-запросы;
- команды просмотра контейнеров, образов, логов и сведений о контейнере выполнялись.

## Версии и служба

Точные значения команд `docker --version`, `docker compose version` и отдельный вывод `systemctl status docker` в приложенных скриншотах не видны. Поэтому номера версий и строка состояния службы здесь не указываются. Фактическая работа Docker подтверждена успешным запуском контейнеров.

Для фиксации версий при следующей проверке:

```bash
docker --version
docker compose version
sudo systemctl status docker --no-pager
```

## Итог

Работоспособность Docker подтверждена практическими действиями: тестовый контейнер `hello-world` завершился с сообщением `Hello from Docker!`, а контейнер nginx запустил веб-сервер и вернул HTTP 200 OK.
