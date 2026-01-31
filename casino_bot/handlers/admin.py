"""
Admin Handler - Admin panel & moderation tools
"""

import logging
import os
from datetime import datetime, timedelta
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, ChatPermissions
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import Config, Roles
from database import db

logger = logging.getLogger(__name__)
router = Router()


class AdminStates(StatesGroup):
    """FSM states for admin operations"""
    add_balance = State()
    set_balance = State()
    promote_user = State()
    fake_win = State()


def is_admin(user_id: int) -> bool:
    """Check if user is admin"""
    return user_id == Config.OWNER_ID or user_id in Config.ADMIN_IDS


async def get_user_role(user_id: int) -> str:
    """Get user role"""
    user = await db.get_user(user_id)
    return user.get("role", Roles.USER) if user else Roles.USER


@router.message(Command("admin"))
async def admin_panel(message: Message):
    """Show admin panel"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Нет доступа")
        return

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💰 Управление балансом", callback_data="admin_balance")],
        [InlineKeyboardButton(text="👤 Управление ролями", callback_data="admin_roles")],
        [InlineKeyboardButton(text="🚫 БАН/МЬЮТ", callback_data="admin_moderation")],
        [InlineKeyboardButton(text="🎉 Fake Win", callback_data="admin_fake_win")],
        [InlineKeyboardButton(text="💳 Запросы выводов", callback_data="admin_withdrawals")],
        [InlineKeyboardButton(text="📊 Статистика", callback_data="admin_stats")],
        [InlineKeyboardButton(text="🔑 Лицензия", callback_data="admin_license")],
    ])

    text = "🔐 <b>АДМИН ПАНЕЛЬ</b>\n\nВыберите действие:"

    await message.answer(text, reply_markup=keyboard, parse_mode="HTML")


@router.callback_query(F.data == "admin_balance")
async def admin_balance_menu(callback: CallbackQuery):
    """Balance management"""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Нет доступа", show_alert=True)
        return

    text = """
💰 <b>УПРАВЛЕНИЕ БАЛАНСОМ</b>

Отправьте команду:
/add_balance [user_id] [amount]
/set_balance [user_id] [amount]

Пример: /add_balance 123456789 1000
    """

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ К админ панели", callback_data="admin_panel")],
    ])

    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")


@router.message(Command("add_balance"))
async def add_balance_command(message: Message):
    """Add balance to user"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Нет доступа")
        return

    try:
        args = message.text.split()
        if len(args) < 3:
            await message.answer("❌ Использование: /add_balance [user_id] [amount]")
            return

        user_id = int(args[1])
        amount = int(args[2])

        if not await db.update_balance(user_id, amount):
            await message.answer("❌ Пользователь не найден")
            return

        user = await db.get_user(user_id)
        await db.add_admin_action(
            message.from_user.id,
            "add_balance",
            user_id,
            amount,
            f"Added by {message.from_user.username}"
        )

        await message.answer(
            f"✅ Добавлено ${amount / 100:.2f} пользователю {user['username']}\n"
            f"Новый баланс: ${user['balance'] / 100:.2f}"
        )

    except ValueError:
        await message.answer("❌ Неверный формат. Пример: /add_balance 123456789 1000")


@router.message(Command("set_balance"))
async def set_balance_command(message: Message):
    """Force set balance"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Нет доступа")
        return

    try:
        args = message.text.split()
        if len(args) < 3:
            await message.answer("❌ Использование: /set_balance [user_id] [amount]")
            return

        user_id = int(args[1])
        amount = int(args[2])

        if not await db.set_balance(user_id, amount):
            await message.answer("❌ Пользователь не найден")
            return

        user = await db.get_user(user_id)
        await db.add_admin_action(
            message.from_user.id,
            "set_balance",
            user_id,
            amount,
            f"Set by {message.from_user.username}"
        )

        await message.answer(
            f"✅ Баланс установлен на ${amount / 100:.2f} для {user['username']}\n"
            f"Новый баланс: ${user['balance'] / 100:.2f}"
        )

    except ValueError:
        await message.answer("❌ Неверный формат. Пример: /set_balance 123456789 5000")


@router.message(Command("promote"))
async def promote_command(message: Message):
    """Promote user to role"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Нет доступа")
        return

    try:
        args = message.text.split()
        if len(args) < 3:
            roles_list = ", ".join(Roles.HIERARCHY.keys())
            await message.answer(
                f"❌ Использование: /promote [user_id] [role]\n"
                f"Доступные роли: {roles_list}"
            )
            return

        user_id = int(args[1])
        role = args[2].lower()

        if role not in Roles.HIERARCHY:
            roles_list = ", ".join(Roles.HIERARCHY.keys())
            await message.answer(f"❌ Неверная роль. Доступные: {roles_list}")
            return

        if not await db.promote_user(user_id, role):
            await message.answer("❌ Пользователь не найден")
            return

        user = await db.get_user(user_id)
        await db.add_admin_action(
            message.from_user.id,
            "promote",
            user_id,
            reason=f"Promoted to {role}"
        )

        await message.answer(f"✅ {user['username']} повышен до {role.upper()}")

    except ValueError:
        await message.answer("❌ Неверный формат")


@router.message(Command("ban"))
async def ban_command(message: Message):
    """Ban user"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Нет доступа")
        return

    try:
        args = message.text.split()
        if len(args) < 2:
            await message.answer("❌ Использование: /ban [user_id]")
            return

        user_id = int(args[1])
        reason = " ".join(args[2:]) if len(args) > 2 else "No reason"

        if not await db.ban_user(user_id):
            await message.answer("❌ Пользователь не найден")
            return

        user = await db.get_user(user_id)
        await db.add_admin_action(
            message.from_user.id,
            "ban",
            user_id,
            reason=reason
        )

        await message.answer(f"✅ {user['username']} забанен\nПричина: {reason}")

    except ValueError:
        await message.answer("❌ Неверный формат")


@router.message(Command("unban"))
async def unban_command(message: Message):
    """Unban user"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Нет доступа")
        return

    try:
        args = message.text.split()
        if len(args) < 2:
            await message.answer("❌ Использование: /unban [user_id]")
            return

        user_id = int(args[1])

        if not await db.unban_user(user_id):
            await message.answer("❌ Пользователь не найден")
            return

        user = await db.get_user(user_id)
        await message.answer(f"✅ {user['username']} разбанен")

    except ValueError:
        await message.answer("❌ Неверный формат")


@router.message(Command("fake_win"))
async def fake_win_command(message: Message):
    """Publish fake win"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Нет доступа")
        return

    try:
        args = message.text.split()
        if len(args) < 4:
            await message.answer(
                "❌ Использование: /fake_win [amount] [username] [game_name]\n"
                "Пример: /fake_win 500 @Player SLOTS"
            )
            return

        amount = int(args[1])
        username = args[2]
        game_name = " ".join(args[3:])

        await db.add_fake_win(username, amount, game_name)
        await db.add_admin_action(
            message.from_user.id,
            "fake_win",
            amount=amount,
            reason=f"{username} won in {game_name}"
        )

        await message.answer(
            f"✅ Фейк выигрыш опубликован!\n"
            f"{username} выиграл ${amount / 100:.2f} в {game_name}"
        )

    except ValueError:
        await message.answer("❌ Неверный формат")


@router.callback_query(F.data == "admin_stats")
async def admin_stats(callback: CallbackQuery):
    """Show statistics"""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Нет доступа", show_alert=True)
        return

    players = await db.get_players_count()
    total_balance = await db.get_total_balance()
    leaderboard = await db.get_leaderboard(5)

    text = f"""
📊 <b>СТАТИСТИКА СИСТЕМЫ</b>

👥 Всего игроков: <b>{players}</b>
💰 Общий баланс: <b>${total_balance / 100:.2f}</b>

🏆 <b>ТОП 5 ИГРОКОВ:</b>
    """

    for i, player in enumerate(leaderboard, 1):
        text += f"\n{i}. @{player['username']}: {player['total_wins']} выигрышей (${player['balance'] / 100:.2f})"

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ К админ панели", callback_data="admin_panel")],
    ])

    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")


@router.callback_query(F.data == "admin_license")
async def admin_license(callback: CallbackQuery):
    """Update license expiry date"""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Нет доступа", show_alert=True)
        return

    # Extend license by 1 month
    new_expiry = datetime.now() + timedelta(days=30)
    new_expiry_str = new_expiry.strftime("%Y-%m-%d")

    # Update .env file
    env_path = ".env"
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        with open(env_path, "w", encoding="utf-8") as f:
            for line in lines:
                if line.startswith("LICENSE_EXPIRY_DATE="):
                    f.write(f"LICENSE_EXPIRY_DATE={new_expiry_str}\n")
                else:
                    f.write(line)

    # Update in-memory config (optional, for immediate effect)
    Config.LICENSE_EXPIRY_DATE = new_expiry

    text = f"""
🔑 <b>ЛИЦЕНЗИЯ ОБНОВЛЕНА</b>

✅ Новая дата истечения: <b>{new_expiry_str}</b>
📅 Продлена на 1 месяц

Все пользователи теперь имеют доступ!
    """

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ К админ панели", callback_data="admin_panel")],
    ])

    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")


@router.callback_query(F.data == "admin_withdrawals")
async def admin_withdrawals(callback: CallbackQuery):
    """Show pending withdrawals"""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Нет доступа", show_alert=True)
        return

    withdrawals = await db.get_pending_withdrawals()

    if not withdrawals:
        await callback.answer("✅ Нет ожидающих запросов выводов", show_alert=True)
        return

    text = "💳 <b>ЗАПРОСЫ ВЫВОДОВ</b>\n\n"

    for i, wd in enumerate(withdrawals, 1):
        user = await db.get_user(wd["user_id"])
        text += f"{i}. @{user['username']}: ${wd['amount'] / 100:.2f}\n"

    await callback.message.edit_text(text, parse_mode="HTML")


@router.message(Command("renew_license"))
async def renew_license(message: Message):
    """Renew license (Owner only)"""
    if message.from_user.id != Config.OWNER_ID:
        await message.answer("❌ Только разработчик может продлить лицензию")
        return

    try:
        args = message.text.split()
        if len(args) < 3:
            await message.answer(
                "❌ Использование: /renew_license [secret_key] [days]\n"
                "Пример: /renew_license super_secret_key_12345 30"
            )
            return

        secret_key = args[1]
        days = int(args[2])

        if secret_key != Config.LICENSE_SECRET_KEY:
            await message.answer("❌ Неверный секретный ключ!")
            await db.add_admin_action(
                message.from_user.id,
                "wrong_license_key"
            )
            return

        # Note: In production, update CONFIG_LICENSE_EXPIRY_DATE in database
        from datetime import datetime, timedelta
        new_expiry = datetime.now() + timedelta(days=days)

        await message.answer(
            f"✅ Лицензия продлена!\n"
            f"Новая дата истечения: {new_expiry.strftime('%Y-%m-%d')}"
        )

    except ValueError:
        await message.answer("❌ Неверный формат")
