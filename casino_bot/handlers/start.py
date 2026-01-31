"""
Start Handler - Welcome & Main Menu
"""

import logging
import random
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from config import Config, Texts, Roles
from database import db

logger = logging.getLogger(__name__)
router = Router()


@router.message(CommandStart())
async def start_handler(message: Message, state: FSMContext):
    """Handle /start command"""
    user_id = message.from_user.id
    
    # Get or create user
    user = await db.get_or_create_user(
        user_id,
        username=message.from_user.username or "",
        first_name=message.from_user.first_name or ""
    )

    # Clear any previous FSM state
    await state.clear()

    # Get online count (real + random offset for "fake activity")
    players_count = await db.get_players_count()
    fake_online = players_count + random.randint(-5, 20)

    # Send welcome message
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎮 Играть", callback_data="show_games")],
        [InlineKeyboardButton(text="💰 Баланс", callback_data="show_balance")],
        [InlineKeyboardButton(text="👥 Рефералы", callback_data="show_referrals")],
        [InlineKeyboardButton(text="📊 Статистика", callback_data="show_stats")],
        [InlineKeyboardButton(text="📞 Поддержка", callback_data="show_support")],
    ])

    await message.answer(
        Texts.WELCOME.format(
            players_online=fake_online,
            balance=user["balance"] / 100
        ),
        reply_markup=keyboard,
        parse_mode="HTML"
    )


@router.message(Command("menu"))
async def menu_handler(message: Message, state: FSMContext):
    """Handle /menu command"""
    user_id = message.from_user.id
    user = await db.get_user(user_id)

    if not user:
        await message.answer("❌ Пользователь не найден. Используйте /start")
        return

    referrals = await db.get_referrals(user_id)

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎮 Играть", callback_data="show_games")],
        [InlineKeyboardButton(text="💰 Баланс", callback_data="show_balance")],
        [InlineKeyboardButton(text="👥 Рефералы ({})".format(len(referrals)), callback_data="show_referrals")],
        [InlineKeyboardButton(text="📊 Статистика", callback_data="show_stats")],
        [InlineKeyboardButton(text="💳 Вывод средств", callback_data="show_withdrawal")],
        [InlineKeyboardButton(text="📞 Поддержка", callback_data="show_support")],
    ])

    await message.answer(
        Texts.MENU.format(
            balance=user["balance"] / 100,
            status=user["role"].upper(),
            referrals=len(referrals)
        ),
        reply_markup=keyboard,
        parse_mode="HTML"
    )


@router.callback_query(F.data == "show_balance")
async def show_balance(callback: CallbackQuery):
    """Show user balance"""
    user_id = callback.from_user.id
    user = await db.get_user(user_id)

    if not user:
        await callback.answer("❌ Пользователь не найден")
        return

    message_text = f"""
💰 <b>Ваш Баланс</b>

Текущий баланс: <b>${user['balance'] / 100:.2f}</b>
Статус: <b>{user['role'].upper()}</b>

Игр сыграно: <b>{user['games_played']}</b>
Выигрышей: <b>{user['total_wins']}</b>

Депозит: /deposit
    """

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎮 К играм", callback_data="show_games")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="show_menu")],
    ])

    await callback.message.edit_text(
        message_text.strip(),
        reply_markup=keyboard,
        parse_mode="HTML"
    )


@router.callback_query(F.data == "show_support")
async def show_support(callback: CallbackQuery):
    """Show support info"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📢 Канал", url=Config.BOT_CHANNEL)],
        [InlineKeyboardButton(text="💬 Поддержка", url=Config.SUPPORT_CHANNEL)],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="show_menu")],
    ])

    await callback.message.edit_text(
        Texts.SUPPORT,
        reply_markup=keyboard,
        parse_mode="HTML"
    )


@router.callback_query(F.data == "show_menu")
async def show_menu(callback: CallbackQuery):
    """Show main menu"""
    user_id = callback.from_user.id
    user = await db.get_user(user_id)

    if not user:
        return

    referrals = await db.get_referrals(user_id)

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎮 Играть", callback_data="show_games")],
        [InlineKeyboardButton(text="💰 Баланс", callback_data="show_balance")],
        [InlineKeyboardButton(text="👥 Рефералы ({})".format(len(referrals)), callback_data="show_referrals")],
        [InlineKeyboardButton(text="📊 Статистика", callback_data="show_stats")],
        [InlineKeyboardButton(text="📞 Поддержка", callback_data="show_support")],
    ])

    await callback.message.edit_text(
        Texts.MENU.format(
            balance=user["balance"] / 100,
            status=user["role"].upper(),
            referrals=len(referrals)
        ),
        reply_markup=keyboard,
        parse_mode="HTML"
    )
