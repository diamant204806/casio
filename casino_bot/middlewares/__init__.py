"""
License Middleware - The "Kill-Switch" for SaaS
Checks license expiry on every request
"""

from datetime import datetime
from typing import Callable, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message, Update, CallbackQuery
from config import Config, Texts
import logging

logger = logging.getLogger(__name__)


class LicenseMiddleware(BaseMiddleware):
    """
    Middleware that checks license expiry date.
    If expired, only Owner can use commands.
    """

    async def __call__(
        self,
        handler: Callable[[Update, dict[str, Any]], Awaitable[Any]],
        event: Update,
        data: dict[str, Any],
    ) -> Any:
        # Get user ID from message or callback
        user_id = None
        if event.message:
            user_id = event.message.from_user.id
        elif event.callback_query:
            user_id = event.callback_query.from_user.id

        # Admins have permanent license
        if user_id in [Config.OWNER_ID] + Config.ADMIN_IDS:
            return await handler(event, data)

        # Check license expiry
        if datetime.now() > Config.LICENSE_EXPIRY_DATE:
            logger.warning(f"License expired! User {user_id} blocked.")
            
            # Send message to user
            if event.message:
                await event.message.answer(
                    Texts.LICENSE_EXPIRED.format(support=Config.SUPPORT_CHANNEL),
                    parse_mode="HTML"
                )
            elif event.callback_query:
                await event.callback_query.answer(
                    "❌ Лицензия истекла!",
                    show_alert=True
                )
            
            return  # Block execution

        # License valid - continue
        return await handler(event, data)


class RateLimitMiddleware(BaseMiddleware):
    """
    Simple rate limiting to prevent spam
    """

    def __init__(self, rate_limit_sec: int = 1):
        self.rate_limit = rate_limit_sec
        self.user_last_action = {}

    async def __call__(
        self,
        handler: Callable[[Update, dict[str, Any]], Awaitable[Any]],
        event: Update,
        data: dict[str, Any],
    ) -> Any:
        user_id = None
        if event.message:
            user_id = event.message.from_user.id
        elif event.callback_query:
            user_id = event.callback_query.from_user.id

        if user_id:
            now = datetime.now().timestamp()
            last_action = self.user_last_action.get(user_id, 0)

            if now - last_action < self.rate_limit:
                logger.debug(f"Rate limit hit for user {user_id}")
                return  # Ignore request

            self.user_last_action[user_id] = now

        return await handler(event, data)


class BanCheckMiddleware(BaseMiddleware):
    """
    Checks if user is banned
    """

    async def __call__(
        self,
        handler: Callable[[Update, dict[str, Any]], Awaitable[Any]],
        event: Update,
        data: dict[str, Any],
    ) -> Any:
        from database import db

        user_id = None
        if event.message:
            user_id = event.message.from_user.id
        elif event.callback_query:
            user_id = event.callback_query.from_user.id

        if user_id:
            user = await db.get_user(user_id)
            if user and user.get("banned"):
                logger.warning(f"Banned user {user_id} tried to use bot")
                if event.message:
                    await event.message.answer("❌ Вы заблокированы администратором.")
                return  # Block

        return await handler(event, data)
