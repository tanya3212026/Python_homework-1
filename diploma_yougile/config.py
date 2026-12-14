import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    BASE_URL = os.getenv("YOUGILE_URL", "https://yougile.com/api-v2/")
    TOKEN = os.getenv("YOUGILE_TOKEN")
    CHAT_ID = os.getenv("YOUGILE_CHAT_ID")
    EMAIL = os.getenv("YOUGILE_EMAIL")
    PASSWORD = os.getenv("YOUGILE_PASSWORD")


print(f"DEBUG CONFIG: TOKEN = {Config.TOKEN}")
print(f"DEBUG CONFIG: CHAT_ID = {Config.CHAT_ID}")
