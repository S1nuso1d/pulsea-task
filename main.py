from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI(
    title="Pulsea — расписание",
    description="API для управления пользователями и расписанием фитнес-клуба.",
    version="1.0.0"
)

WORKOUTS = [
    {"id": 1, "title": "Йога", "coach": "Анна", "time": "09:00", "spots": 3, "booked": []},
    {"id": 2, "title": "Пилатес", "coach": "Мария", "time": "11:00", "spots": 0, "booked": []},
    {"id": 3, "title": "Сайкл", "coach": "Игорь", "time": "13:00", "spots": 5, "booked": []},
    {"id": 4, "title": "Стретчинг", "coach": "Анна", "time": "18:00", "spots": 1, "booked": []},
    {"id": 5, "title": "Бокс", "coach": "Игорь", "time": "20:00", "spots": 2, "booked": []},
]

USERS = []


class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)


def get_workout(workout_id: int) -> dict:
    for workout in WORKOUTS:
        if workout["id"] == workout_id:
            return workout

    raise HTTPException(status_code=404, detail="Тренировка не найдена")


def get_user(user_id: int) -> dict:
    for user in USERS:
        if user["id"] == user_id:
            return user

    raise HTTPException(status_code=404, detail="Пользователь не найден")


@app.get("/", tags=["Общее"], summary="Проверка работы API")
def root() -> dict:
    return {"ok": True}


# Пользователи
@app.get("/users", tags=["Пользователи"], summary="Список пользователей")
def get_users() -> list[dict]:
    return USERS


@app.post("/users", tags=["Пользователи"], summary="Создать пользователя", status_code=201)
def create_user(user_data: UserCreate) -> dict:
    name = user_data.name.strip()

    if not name:
        raise HTTPException(status_code=422, detail="Введите имя пользователя")

    if USERS:
        user_id = USERS[-1]["id"] + 1
    else:
        user_id = 1

    user = {"id": user_id, "name": name}
    USERS.append(user)

    return user


@app.get("/users/{user_id}", tags=["Пользователи"], summary="Найти пользователя")
def read_user(user_id: int) -> dict:
    return get_user(user_id)


# Тренировки
@app.get("/workouts", tags=["Тренировки"], summary="Список тренировок")
def get_workouts(coach: str | None = Query(default=None, description="Имя тренера")) -> list[dict]:
    result = []

    for workout in WORKOUTS:
        if coach is None or workout["coach"] == coach:
            result.append(workout)

    return result


# Запись на тренировку
@app.post("/workouts/{workout_id}/book/{user_id}", tags=["Запись"], summary="Записать пользователя")
def book_workout(workout_id: int, user_id: int) -> dict:
    workout = get_workout(workout_id)
    get_user(user_id)

    if user_id in workout["booked"]:
        raise HTTPException(status_code=409, detail="Вы уже записаны")

    if workout["spots"] <= 0:
        raise HTTPException(status_code=400, detail="Мест нет")

    workout["spots"] -= 1
    workout["booked"].append(user_id)

    return workout


# Отмена записи
@app.delete("/workouts/{workout_id}/book/{user_id}", tags=["Запись"], summary="Отменить запись")
def cancel_booking(workout_id: int, user_id: int) -> dict:
    workout = get_workout(workout_id)
    get_user(user_id)

    if user_id not in workout["booked"]:
        raise HTTPException(status_code=404, detail="Пользователь не записан")

    workout["booked"].remove(user_id)
    workout["spots"] += 1

    return workout
