"""
Configuration Module
Manages all environment variables and constants
"""

import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()


class Config:
    # ============== TELEGRAM ==============
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
    OWNER_ID: int = int(os.getenv("OWNER_ID", "0"))
    ADMIN_IDS: list = [int(x.strip()) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()]
    SUPPORT_CHAT_ID: int = int(os.getenv("SUPPORT_CHAT_ID", "0"))

    # ============== LICENSE ==============
    LICENSE_EXPIRY_DATE: datetime = datetime.strptime(
        os.getenv("LICENSE_EXPIRY_DATE", "2026-12-31"),
        "%Y-%m-%d"
    )
    LICENSE_SECRET_KEY: str = os.getenv("LICENSE_SECRET_KEY", "super_secret_key")

    # ============== CRYPTOBOT ==============
    CRYPTOBOT_API_KEY: str = os.getenv("CRYPTOBOT_API_KEY", "")
    CRYPTOBOT_ASSET: str = os.getenv("CRYPTOBOT_ASSET", "USDT")

    # ============== DATABASE ==============
    DB_PATH: str = os.getenv("DB_PATH", "./casino.db")
    BACKUP_INTERVAL: int = int(os.getenv("BACKUP_INTERVAL", "3600"))

    # ============== GAME SETTINGS ==============
    MIN_BET: int = int(os.getenv("MIN_BET", "10"))
    MAX_BET: int = int(os.getenv("MAX_BET", "100000"))
    STARTING_BALANCE: int = int(os.getenv("STARTING_BALANCE", "10000"))

    # ============== CHANNELS ==============
    BOT_CHANNEL: str = os.getenv("BOT_CHANNEL", "https://t.me/your_channel")
    SUPPORT_CHANNEL: str = os.getenv("SUPPORT_CHANNEL", "https://t.me/your_support")

    # ============== DEBUG ==============
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")


# Role constants
class Roles:
    OWNER = "owner"
    ADMIN = "admin"
    MODERATOR = "moderator"
    USER = "user"

    HIERARCHY = {
        OWNER: 4,
        ADMIN: 3,
        MODERATOR: 2,
        USER: 1,
    }

    @staticmethod
    def has_permission(user_role: str, required_role: str) -> bool:
        """Check if user has required role or higher"""
        user_level = Roles.HIERARCHY.get(user_role, 0)
        required_level = Roles.HIERARCHY.get(required_role, 1)
        return user_level >= required_level


# UI Texts (Professional & Engaging)
class Texts:
    WELCOME = """
🎰 <b>Добро пожаловать в Elite Casino! 🎰</b>

💎 <b>Мы работаем быстро, качественно, прибыльно.</b>
Мы ценим каждого игрока! 💰

👥 <b>Игроков онлайн:</b> {players_online}
💰 <b>Ваш баланс:</b> ${balance}

📊 Выберите действие:
"""

    MENU = """
🎮 <b>Главное Меню</b>

💰 Баланс: <b>${balance}</b>
🎯 Статус: <b>{status}</b>
👥 Рефералов: <b>{referrals}</b>

Выберите игру или действие ⬇️
"""

    LICENSE_EXPIRED = """
❌ <b>ЛИЦЕНЗИЯ ИСТЕКЛА</b>

Бот находится в режиме обслуживания.
Свяжитесь с разработчиком для продления лицензии.

Служба поддержки: {support}
"""

    INSUFFICIENT_BALANCE = "❌ Недостаточно средств! Ваш баланс: ${balance}"
    INVALID_BET = "❌ Ставка должна быть от ${min_bet} до ${max_bet}"

    WIN = "🎉 <b>ВЫИГРЫШ!</b> +${amount} 💰"
    LOSE = "😔 <b>ПРОИГРЫШ:</b> -{amount}$ 💸"

    SUPPORT = f"""
📞 <b>Служба Поддержки</b>

Свяжитесь с нами:
🔗 Канал: {Config.BOT_CHANNEL}
💬 Техподдержка: {Config.SUPPORT_CHANNEL}

Мы всегда готовы помочь! ✨
"""
