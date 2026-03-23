import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from database import get_db_connection, init_db

# Логировние
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Запуск микросервиса. Проверка базы данных...")
    try:
        init_db()
        logger.info("База данных инициализирована.")
    except Exception as e:
        logger.error(f"Ошибка при работе с БД: {e}")
    yield
    logger.info("Остановка микросервиса")


app = FastAPI(title="ToDo Microservice API", lifespan=lifespan)


class TaskCreate(BaseModel):
    title: str


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    is_done: Optional[bool] = None


# POST: Создать задачу
@app.post("/tasks/", status_code=201)
def create_task(task: TaskCreate):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO tasks (title) VALUES (%s) RETURNING id, title, is_done;",
        (task.title,)
    )
    new_task = cursor.fetchone()
    conn.commit()
    cursor.close()
    conn.close()

    logger.info(f"Создана новая задача: {new_task['title']} (ID: {new_task['id']})")
    return new_task


# GET: Получить все задачи
@app.get("/tasks/")
def get_tasks():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tasks ORDER BY id ASC;")
    tasks = cursor.fetchall()

    cursor.close()
    conn.close()

    logger.info(f"Запрошен список задач. Отправлено: {len(tasks)} шт.")
    return tasks


# PATCH: Обновить задачу
@app.patch("/tasks/{task_id}")
def update_task(task_id: int, task: TaskUpdate):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tasks WHERE id = %s;", (task_id,))
    if not cursor.fetchone():
        cursor.close()
        conn.close()
        logger.warning(f"Попытка обновить несуществующую задачу с ID: {task_id}")
        raise HTTPException(status_code=404, detail="Задача с таким ID не найдена")

    if task.title is not None:
        cursor.execute("UPDATE tasks SET title = %s WHERE id = %s ;", (task.title, task_id))
    if task.is_done is not None:
        cursor.execute("UPDATE tasks SET is_done = %s WHERE id = %s;", (task.is_done, task_id))

    cursor.execute("SELECT * FROM tasks WHERE id = %s;", (task_id,))
    updated_task = cursor.fetchone()

    conn.commit()
    cursor.close()
    conn.close()

    logger.info(f"Обновлена задача с ID: {task_id}")
    return updated_task


# DELETE: Удалить задачу
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tasks WHERE id = %s;", (task_id,))
    if not cursor.fetchone():
        cursor.close()
        conn.close()
        logger.warning(f"Попытка удалить несуществующую задачу с ID: {task_id}")
        raise HTTPException(status_code=404, detail="Задача с таким ID не найдена")

    cursor.execute("DELETE FROM tasks WHERE id = %s;", (task_id,))
    conn.commit()
    cursor.close()
    conn.close()

    logger.info(f"Удалена задача с ID: {task_id}")
    return {"message": "Задача успешно удалена"}