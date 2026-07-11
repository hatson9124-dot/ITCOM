import sqlite3
from datetime import datetime

DB_NAME = "leads.db"

def init_db():
    """Создаёт таблицу заявок, если её нет"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            city TEXT,
            contact TEXT,
            product TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()
    print("✅ База данных инициализирована")

def save_lead(user_id, username, city, contact, product):
    """Сохраняет новую заявку"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO leads (user_id, username, city, contact, product, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (user_id, username, city, contact, product, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_all_leads():
    """Возвращает все заявки"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM leads ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows

def delete_lead(lead_id):
    """Удаляет заявку по ID"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM leads WHERE id = ?", (lead_id,))
    deleted = cursor.rowcount
    conn.commit()
    conn.close()
    return deleted

def clear_all_leads():
    """Удаляет ВСЕ заявки"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM leads")
    deleted = cursor.rowcount
    conn.commit()
    conn.close()
    return deleted