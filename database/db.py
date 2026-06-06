import aiosqlite
import os

DB_PATH = "foodlens.db"


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                language TEXT DEFAULT 'ru',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS food_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                dish_name TEXT,
                calories REAL,
                protein REAL,
                fat REAL,
                carbs REAL,
                logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)
        await db.commit()


async def get_user_language(user_id: int) -> str:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT language FROM users WHERE user_id = ?", (user_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else "ru"


async def set_user_language(user_id: int, language: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO users (user_id, language)
            VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET language = ?
        """, (user_id, language, language))
        await db.commit()


async def save_food_log(user_id: int, dish_name: str, calories: float,
                        protein: float, fat: float, carbs: float):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO food_log (user_id, dish_name, calories, protein, fat, carbs)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, dish_name, calories, protein, fat, carbs))
        await db.commit()


async def get_today_log(user_id: int) -> list:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("""
            SELECT dish_name, calories, protein, fat, carbs
            FROM food_log
            WHERE user_id = ? AND DATE(logged_at) = DATE('now')
            ORDER BY logged_at DESC
        """, (user_id,)) as cursor:
            return await cursor.fetchall()