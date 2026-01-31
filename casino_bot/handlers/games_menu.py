"""
Games Handler - Show available games & game selection
"""

import logging
from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from config import Config

logger = logging.getLogger(__name__)
router = Router()


@router.callback_query(F.data == "show_games")
async def show_games(callback: CallbackQuery):
    """Show available games"""
    
    games_list = """
🎰 <b>ДОСТУПНЫЕ ИГРЫ</b>

1. 🎲 <b>DICE (Кубик)</b>
   Ставьте на LOW (1-3) или HIGH (4-6)
   Выигрыш: x2

2. 🎰 <b>SLOTS (777)</b>
   Классическая машина удачи
   Jackpot: x20

3. 💎 <b>MINES (Минёры)</b>
   Открывайте ячейки, избегайте бомб
   Переменный выигрыш

4. 🎡 <b>ROULETTE (Рулетка)</b>
   Красное, чёрное или зеро?
   Выигрыш: x2 - x36

5. 🃏 <b>BLACKJACK</b>
   Классическое казино
   Выигрыш: x2

Выберите игру ⬇️
    """

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎲 DICE", callback_data="game_dice")],
        [InlineKeyboardButton(text="🎰 SLOTS", callback_data="game_slots")],
        [InlineKeyboardButton(text="💎 MINES", callback_data="game_mines")],
        [InlineKeyboardButton(text="🎡 ROULETTE", callback_data="game_roulette")],
        [InlineKeyboardButton(text="🃏 BLACKJACK", callback_data="game_blackjack")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="show_menu")],
    ])

    await callback.message.edit_text(
        games_list,
        reply_markup=keyboard,
        parse_mode="HTML"
    )


@router.callback_query(F.data == "game_dice")
async def select_dice(callback: CallbackQuery):
    """Select DICE game"""
    
    text = """
🎲 <b>DICE GAME</b>

Предсказать результат броска кубика:
• LOW (1-3)
• HIGH (4-6)

Выигрыш: x2

Выберите ставку:
    """

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="$0.50", callback_data="dice_bet_50")],
        [InlineKeyboardButton(text="$1.00", callback_data="dice_bet_100")],
        [InlineKeyboardButton(text="$5.00", callback_data="dice_bet_500")],
        [InlineKeyboardButton(text="$10.00", callback_data="dice_bet_1000")],
        [InlineKeyboardButton(text="⬅️ К играм", callback_data="show_games")],
    ])

    await callback.message.edit_text(
        text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )


@router.callback_query(F.data == "game_slots")
async def select_slots(callback: CallbackQuery):
    """Select SLOTS game"""
    
    text = """
🎰 <b>SLOTS GAME</b>

Крутите барабан и ловите комбинации:

🍒 🍋 🍊 🎰 7️⃣

7️⃣ 7️⃣ 7️⃣ = x20 JACKPOT!
Две семёрки = x3
Две одинаковые = x3

Выберите ставку:
    """

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="$0.50", callback_data="slots_bet_50")],
        [InlineKeyboardButton(text="$1.00", callback_data="slots_bet_100")],
        [InlineKeyboardButton(text="$5.00", callback_data="slots_bet_500")],
        [InlineKeyboardButton(text="$10.00", callback_data="slots_bet_1000")],
        [InlineKeyboardButton(text="⬅️ К играм", callback_data="show_games")],
    ])

    await callback.message.edit_text(
        text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )


@router.callback_query(F.data == "game_mines")
async def select_mines(callback: CallbackQuery):
    """Select MINES game"""
    
    text = """
💎 <b>MINES GAME</b>

Открывайте ячейки и ловите сокровища!
Каждый безопасный клик увеличивает выигрыш.

❓ = Закрыто
💎 = Сокровище
💣 = Бомба (Конец игры)

Выигрыш увеличивается с каждым кликом!

Выберите ставку:
    """

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="$0.50", callback_data="mines_bet_50")],
        [InlineKeyboardButton(text="$1.00", callback_data="mines_bet_100")],
        [InlineKeyboardButton(text="$5.00", callback_data="mines_bet_500")],
        [InlineKeyboardButton(text="$10.00", callback_data="mines_bet_1000")],
        [InlineKeyboardButton(text="⬅️ К играм", callback_data="show_games")],
    ])

    await callback.message.edit_text(
        text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )


@router.callback_query(F.data == "game_roulette")
async def select_roulette(callback: CallbackQuery):
    """Select ROULETTE game"""
    
    text = """
🎡 <b>ROULETTE GAME</b>

Классическая рулетка:
🔴 RED (x2)
⚫ BLACK (x2)
🟢 ZERO (x36)

Ставьте и выигрывайте!

Выберите цвет и ставку:
    """

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔴 RED - $1", callback_data="roulette_red_100")],
        [InlineKeyboardButton(text="⚫ BLACK - $1", callback_data="roulette_black_100")],
        [InlineKeyboardButton(text="🟢 ZERO - $1", callback_data="roulette_zero_100")],
        [InlineKeyboardButton(text="🔴 RED - $5", callback_data="roulette_red_500")],
        [InlineKeyboardButton(text="⚫ BLACK - $5", callback_data="roulette_black_500")],
        [InlineKeyboardButton(text="⬅️ К играм", callback_data="show_games")],
    ])

    await callback.message.edit_text(
        text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )


@router.callback_query(F.data == "game_blackjack")
async def select_blackjack(callback: CallbackQuery):
    """Select BLACKJACK game"""
    
    text = """
🃏 <b>BLACKJACK GAME</b>

Получите карты и попытайтесь набрать 21!

Выигрыш: x2

Выберите ставку:
    """

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="$0.50", callback_data="blackjack_bet_50")],
        [InlineKeyboardButton(text="$1.00", callback_data="blackjack_bet_100")],
        [InlineKeyboardButton(text="$5.00", callback_data="blackjack_bet_500")],
        [InlineKeyboardButton(text="$10.00", callback_data="blackjack_bet_1000")],
        [InlineKeyboardButton(text="⬅️ К играм", callback_data="show_games")],
    ])

    await callback.message.edit_text(
        text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )
