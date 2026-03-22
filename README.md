# Notes Service (mywebapp)

## Варіант (N=9)

- V2 = (9 % 2) + 1 = 2: конфіг-файл, PostgreSQL
- V3 = (9 % 3) + 1 = 1: Notes Service
- V5 = (9 % 5) + 1 = 5: порт 5000

## Призначення

Сервіс для зберігання текстових нотаток. API: GET /notes, POST /notes, GET /notes/<id>.

## Локальний запуск

1. PostgreSQL: `docker compose -f docker-compose.dev.yml up -d`
2. `cp config.local.yaml.example config.local.yaml` — налаштуйте пароль БД
3. `python migrations/migrate.py` (з кореня репо)
4. `python -m app.main`

## API

| Метод | Шлях | Опис |
|-------|------|------|
| GET | / | Список ендпоінтів (Accept: text/html) |
| GET | /notes | Список нотаток (id, title) |
| POST | /notes | Створити нотатку (title, content) |
| GET | /notes/<id> | Деталі нотатки |
| GET | /health/alive | Завжди 200 |
| GET | /health/ready | 200 якщо БД доступна |

Accept: text/html — HTML, application/json — JSON.

## Розгортання на VM

1. Ubuntu Server 22.04+, 1 CPU, 1GB RAM, 10GB disk
2. Клонувати репо, `cd deployment-lab1`
3. `sudo bash deploy/install.sh`
4. Опціонально: `MYWEBAPP_DB_PASSWORD=secret sudo -E bash deploy/install.sh`

Після встановлення: http://<VM_IP>/ — кореневий ендпоінт.

## Тестування

```bash
curl http://localhost/
curl -H "Accept: application/json" http://localhost/notes
curl -X POST -H "Content-Type: application/json" -d '{"title":"Test","content":"Body"}' http://localhost/notes
curl http://localhost/notes/1
```
