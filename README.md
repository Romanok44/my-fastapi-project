# My FastAPI Project

Проект из двух микросервисов на FastAPI, упакованных в Docker:
1. **ToDo Service** (`todo_app`) — CRUD-задачи, данные в SQLite.
2. **Short URL Service** (`shorturl_app`) — сокращение ссылок, данные в SQLite.

## Структура
- `todo_app/` — main.py, requirements.txt, Dockerfile
- `shorturl_app/` — main.py, requirements.txt, Dockerfile

## Запуск через Docker
1. Создать именованные тома:
   docker volume create todo_data
   docker volume create shorturl_data
2. Собрать образы:
   docker build -t todo-service:latest ./todo_app
   docker build -t shorturl-service:latest ./shorturl_app
3. Запустить контейнеры:
   docker run -d -p 8000:80 -v todo_data:/app/data todo-service:latest
   docker run -d -p 8001:80 -v shorturl_data:/app/data shorturl-service:latest

## Документация API
- ToDo: http://localhost:8000/docs
- Short URL: http://localhost:8001/docs

## Образы на Docker Hub
- <логин_hub>/todo-service:latest
- <логин_hub>/shorturl-service:latest

> Примечание: порт 8000 на был занят сторонним
> приложением, контейнер доступен по IP машины, например
> http://192.168.1.58:8000/docs.