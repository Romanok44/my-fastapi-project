import os
import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

# Путь к базе данных ВНУТРИ контейнера
DB_PATH = '/app/data/todo.db'

# Создаём папку /app/data, если её нет (на случай локального запуска без Docker)
os.makedirs('/app/data', exist_ok=True)

app = FastAPI(title="ToDo Service")


class ItemCreate(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False


class ItemUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


# Инициализации БД
def init_db():
    """Создаёт таблицу items, если её ещё нет."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            completed BOOLEAN DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()


# Вызываем создание таблицы СРАЗУ при старте приложения
init_db()


def get_db():
    """Вспомогательная функция для подключения к БД."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Чтобы результаты были как словари
    return conn


# Эндпоинты API

@app.post("/items")
def create_item(item: ItemCreate):
    """POST /items — создание задачи"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO items (title, description, completed) VALUES (?, ?, ?)",
        (item.title, item.description, item.completed)
    )
    conn.commit()
    item_id = cursor.lastrowid
    conn.close()
    return {"id": item_id, **item.dict()}


@app.get("/items")
def get_items():
    """GET /items — получение списка всех задач"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM items")
    items = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return items


@app.get("/items/{item_id}")
def get_item(item_id: int):
    """GET /items/{item_id} — получение задачи по ID"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))
    item = cursor.fetchone()
    conn.close()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return dict(item)


@app.put("/items/{item_id}")
def update_item(item_id: int, item: ItemUpdate):
    """PUT /items/{item_id} — обновление задачи"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))
    db_item = cursor.fetchone()
    if not db_item:
        conn.close()
        raise HTTPException(status_code=404, detail="Item not found")

    title = item.title if item.title is not None else db_item['title']
    description = item.description if item.description is not None else db_item['description']
    completed = item.completed if item.completed is not None else db_item['completed']

    cursor.execute(
        "UPDATE items SET title = ?, description = ?, completed = ? WHERE id = ?",
        (title, description, completed, item_id)
    )
    conn.commit()
    conn.close()
    return {"id": item_id, "title": title, "description": description, "completed": completed}


@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    """DELETE /items/{item_id} — удаление задачи"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM items WHERE id = ?", (item_id,))
    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Item not found")
    conn.commit()
    conn.close()
    return {"message": "Item deleted successfully"}