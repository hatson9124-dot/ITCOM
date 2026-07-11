import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

# Получаем список администраторов (ID через запятую)
admin_ids_str = os.getenv("ADMIN_IDS", "")
ADMIN_IDS = [id.strip() for id in admin_ids_str.split(",") if id.strip()]