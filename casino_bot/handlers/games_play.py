"""
Game Play Handler - Execute games and process results
"""

import logging
import json
from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import Config, Texts
from database import db
from services import DiceGame, SlotsGame, MinesGame, RouletteGame, BlackjackGame

logger = logging.getLogger(__name__)
router = Router()


class GameStates(StatesGroup):
    """FSM states for games"""
    playing_dice = State()
    playing_slots = State()
    playing_mines = State()
    playing_roulette = State()
    playing_blackjack = State()
    selecting_mine_cell = State()


# ============== DICE GAME ==============

@router.callback_query(F.data.startswith("dice_bet_"))
async def dice_bet_selected(callback: CallbackQuery, state: FSMContext):
    """Dice game bet selected"""
    user_id = callback.from_user.id
    user = await db.get_user(user_id)

    if not user:
        await callback.answer("❌ Пользователь не найден")
        return

    # Parse bet amount
    bet_str = callback.data.replace("dice_bet_", "")
    bet_amount = int(bet_str)

    if user["balance"] < bet_amount:
        await callback.answer(
            Texts.INSUFFICIENT_BALANCE.format(balance=user["balance"] / 100),
            show_alert=True
        )
        return

    if not (Config.MIN_BET <= bet_amount <= Config.MAX_BET):
        await callback.answer(
            Texts.INVALID_BET.format(
                min_bet=Config.MIN_BET / 100,
                max_bet=Config.MAX_BET / 100
            ),
            show_alert=True
        )
        return

    # Save state
    await state.set_state(GameStates.playing_dice)
    await state.update_data(bet_amount=bet_amount)

    # Show prediction options
    text = "🎲 Выберите предсказание:"

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📉 LOW (1-3)", callback_data="dice_pred_low")],
        [InlineKeyboardButton(text="📈 HIGH (4-6)", callback_data="dice_pred_high")],
    ])

    await callback.message.edit_text(text, reply_markup=keyboard)


@router.callback_query(F.data.startswith("dice_pred_"))
async def dice_play(callback: CallbackQuery, state: FSMContext):
    """Play dice game"""
    user_id = callback.from_user.id
    user = await db.get_user(user_id)

    if not user:
        return

    data = await state.get_data()
    bet_amount = data.get("bet_amount", 0)
    prediction = callback.data.replace("dice_pred_", "")

    # Deduct bet
    if not await db.update_balance(user_id, -bet_amount):
        await callback.answer("❌ Недостаточно средств!")
        await state.clear()
        return

    # Play game
    result = DiceGame.play(bet_amount, prediction)

    # Add win
    if result.is_win:
        await db.update_balance(user_id, result.win_amount)

    # Log game
    await db.add_game_result(
        user_id,
        "DICE",
        bet_amount,
        result.win_amount if result.is_win else 0,
        result.is_win,
        result.data
    )

    # Clear state
    await state.clear()

    # Send result
    text = result.message
    if result.is_win:
        text += f"\n\n💰 Новый баланс: ${(user['balance'] + result.win_amount) / 100:.2f}"
    else:
        text += f"\n\n💸 Новый баланс: ${(user['balance'] - bet_amount) / 100:.2f}"

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎲 Ещё раз", callback_data="game_dice")],
        [InlineKeyboardButton(text="🎮 К другим играм", callback_data="show_games")],
    ])

    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")


# ============== SLOTS GAME ==============

@router.callback_query(F.data.startswith("slots_bet_"))
async def slots_play(callback: CallbackQuery, state: FSMContext):
    """Play slots game"""
    user_id = callback.from_user.id
    user = await db.get_user(user_id)

    if not user:
        return

    # Parse bet
    bet_str = callback.data.replace("slots_bet_", "")
    bet_amount = int(bet_str)

    if user["balance"] < bet_amount:
        await callback.answer(Texts.INSUFFICIENT_BALANCE.format(balance=user["balance"] / 100), show_alert=True)
        return

    # Deduct bet
    await db.update_balance(user_id, -bet_amount)

    # Play
    result = SlotsGame.play(bet_amount)

    # Add win
    if result.is_win:
        await db.update_balance(user_id, result.win_amount)

    # Log
    await db.add_game_result(
        user_id, "SLOTS", bet_amount,
        result.win_amount if result.is_win else 0,
        result.is_win, result.data
    )

    # Send result
    text = result.message
    if result.is_win:
        text += f"\n\n💰 Новый баланс: ${(user['balance'] + result.win_amount) / 100:.2f}"
    else:
        text += f"\n\n💸 Новый баланс: ${(user['balance'] - bet_amount) / 100:.2f}"

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎰 Ещё раз", callback_data="game_slots")],
        [InlineKeyboardButton(text="🎮 К другим играм", callback_data="show_games")],
    ])

    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")


# ============== MINES GAME ==============

@router.callback_query(F.data.startswith("mines_bet_"))
async def mines_bet_selected(callback: CallbackQuery, state: FSMContext):
    """Mines game started"""
    user_id = callback.from_user.id
    user = await db.get_user(user_id)

    if not user:
        return

    bet_str = callback.data.replace("mines_bet_", "")
    bet_amount = int(bet_str)

    if user["balance"] < bet_amount:
        await callback.answer(Texts.INSUFFICIENT_BALANCE.format(balance=user["balance"] / 100), show_alert=True)
        return

    # Deduct bet
    await db.update_balance(user_id, -bet_amount)

    # Generate game
    game_state = MinesGame.generate_game_state()

    # Save state
    await state.set_state(GameStates.playing_mines)
    await state.update_data(
        bet_amount=bet_amount,
        game_state=game_state,
        cashed_out=False
    )

    # Show game
    text = f"""
💎 <b>MINES GAME</b>

Баланс: ${(user['balance'] - bet_amount) / 100:.2f}
Ставка: ${bet_amount / 100:.2f}

{MinesGame.render_grid(game_state)}

Кликайте на ячейки для открытия! ⬇️
    """

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"1️⃣", callback_data="mine_click_0"),
         InlineKeyboardButton(text=f"2️⃣", callback_data="mine_click_1"),
         InlineKeyboardButton(text=f"3️⃣", callback_data="mine_click_2")],
        [InlineKeyboardButton(text=f"4️⃣", callback_data="mine_click_3"),
         InlineKeyboardButton(text=f"5️⃣", callback_data="mine_click_4"),
         InlineKeyboardButton(text=f"6️⃣", callback_data="mine_click_5")],
        [InlineKeyboardButton(text=f"7️⃣", callback_data="mine_click_6"),
         InlineKeyboardButton(text=f"8️⃣", callback_data="mine_click_7"),
         InlineKeyboardButton(text=f"9️⃣", callback_data="mine_click_8")],
        [InlineKeyboardButton(text="💰 КЕШИРОВАТЬ", callback_data="mine_cashout")],
    ])

    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")


@router.callback_query(F.data.startswith("mine_click_"))
async def mine_click(callback: CallbackQuery, state: FSMContext):
    """Click mine cell"""
    user_id = callback.from_user.id
    user = await db.get_user(user_id)

    data = await state.get_data()
    game_state = data.get("game_state", {})
    bet_amount = data.get("bet_amount", 0)

    cell_index = int(callback.data.replace("mine_click_", ""))

    # Play turn
    result = MinesGame.play_turn(game_state, cell_index, bet_amount)

    if result.is_win:  # Hit mine
        # Game over - no win
        result_text = result.message
        result_text += f"\n💸 Потеря: ${bet_amount / 100:.2f}"
        result_text += f"\n💰 Новый баланс: ${(user['balance'] - bet_amount) / 100:.2f}"

        await db.add_game_result(user_id, "MINES", bet_amount, 0, False, result.data)

        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="💎 Новая игра", callback_data="game_mines")],
            [InlineKeyboardButton(text="🎮 К другим играм", callback_data="show_games")],
        ])

        await state.clear()
        await callback.message.edit_text(result_text, reply_markup=keyboard, parse_mode="HTML")

    else:
        # Safe - continue
        await state.update_data(game_state=game_state)

        result_data = json.loads(result.data)
        potential_win = result_data.get("potential_win", 0)

        text = result.message
        text += f"\n\n💰 Можете кешировать сейчас! 🎯"

        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=f"1️⃣", callback_data="mine_click_0"),
             InlineKeyboardButton(text=f"2️⃣", callback_data="mine_click_1"),
             InlineKeyboardButton(text=f"3️⃣", callback_data="mine_click_2")],
            [InlineKeyboardButton(text=f"4️⃣", callback_data="mine_click_3"),
             InlineKeyboardButton(text=f"5️⃣", callback_data="mine_click_4"),
             InlineKeyboardButton(text=f"6️⃣", callback_data="mine_click_5")],
            [InlineKeyboardButton(text=f"7️⃣", callback_data="mine_click_6"),
             InlineKeyboardButton(text=f"8️⃣", callback_data="mine_click_7"),
             InlineKeyboardButton(text=f"9️⃣", callback_data="mine_click_8")],
            [InlineKeyboardButton(text="💰 КЕШИРОВАТЬ", callback_data="mine_cashout")],
        ])

        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")


@router.callback_query(F.data == "mine_cashout")
async def mine_cashout(callback: CallbackQuery, state: FSMContext):
    """Cash out from mines"""
    user_id = callback.from_user.id
    user = await db.get_user(user_id)

    data = await state.get_data()
    game_state = data.get("game_state", {})
    bet_amount = data.get("bet_amount", 0)

    potential_win = int(bet_amount * game_state["current_multiplier"])

    # Add win
    await db.update_balance(user_id, potential_win)

    # Log
    await db.add_game_result(
        user_id, "MINES", bet_amount, potential_win, True,
        json.dumps({"game": "mines", "result": "cashout", "multiplier": game_state["current_multiplier"]})
    )

    text = f"""
💰 <b>MINES - CASHOUT</b>

🎉 Вы кешировали выигрыш!
💎 Сейф клики: {game_state['safe_clicks']}
✖️ Множитель: x{game_state['current_multiplier']:.1f}

💰 Выигрыш: ${potential_win / 100:.2f}
💼 Новый баланс: ${(user['balance'] + potential_win) / 100:.2f}
    """

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💎 Новая игра", callback_data="game_mines")],
        [InlineKeyboardButton(text="🎮 К другим играм", callback_data="show_games")],
    ])

    await state.clear()
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")


# ============== ROULETTE GAME ==============

@router.callback_query(F.data.startswith("roulette_"))
async def roulette_play(callback: CallbackQuery, state: FSMContext):
    """Play roulette"""
    user_id = callback.from_user.id
    user = await db.get_user(user_id)

    if not user:
        return

    # Parse: roulette_COLOR_AMOUNT
    parts = callback.data.split("_")
    color = parts[1]  # red, black, zero
    bet_str = parts[2]
    bet_amount = int(bet_str)

    if user["balance"] < bet_amount:
        await callback.answer(Texts.INSUFFICIENT_BALANCE.format(balance=user["balance"] / 100), show_alert=True)
        return

    # Deduct bet
    await db.update_balance(user_id, -bet_amount)

    # Play
    result = RouletteGame.play(bet_amount, color)

    # Add win
    if result.is_win:
        await db.update_balance(user_id, result.win_amount)

    # Log
    await db.add_game_result(
        user_id, "ROULETTE", bet_amount,
        result.win_amount if result.is_win else 0,
        result.is_win, result.data
    )

    text = result.message
    if result.is_win:
        text += f"\n\n💰 Новый баланс: ${(user['balance'] + result.win_amount) / 100:.2f}"
    else:
        text += f"\n\n💸 Новый баланс: ${(user['balance'] - bet_amount) / 100:.2f}"

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎡 Ещё раз", callback_data="game_roulette")],
        [InlineKeyboardButton(text="🎮 К другим играм", callback_data="show_games")],
    ])

    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")


# ============== BLACKJACK GAME ==============

@router.callback_query(F.data.startswith("blackjack_bet_"))
async def blackjack_play(callback: CallbackQuery, state: FSMContext):
    """Play blackjack"""
    user_id = callback.from_user.id
    user = await db.get_user(user_id)

    if not user:
        return

    bet_str = callback.data.replace("blackjack_bet_", "")
    bet_amount = int(bet_str)

    if user["balance"] < bet_amount:
        await callback.answer(Texts.INSUFFICIENT_BALANCE.format(balance=user["balance"] / 100), show_alert=True)
        return

    # Deduct bet
    await db.update_balance(user_id, -bet_amount)

    # Generate cards
    deck = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"] * 4
    import random
    random.shuffle(deck)

    user_cards = [deck.pop(), deck.pop()]
    dealer_visible = deck.pop()

    # Play
    result = BlackjackGame.play(bet_amount, user_cards, dealer_visible)

    # Add win
    if result.is_win:
        await db.update_balance(user_id, result.win_amount)

    # Log
    await db.add_game_result(
        user_id, "BLACKJACK", bet_amount,
        result.win_amount if result.is_win else 0,
        result.is_win, result.data
    )

    text = result.message
    if result.is_win:
        text += f"\n\n💰 Новый баланс: ${(user['balance'] + result.win_amount) / 100:.2f}"
    else:
        text += f"\n\n💸 Новый баланс: ${(user['balance'] - bet_amount) / 100:.2f}"

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🃏 Ещё раз", callback_data="game_blackjack")],
        [InlineKeyboardButton(text="🎮 К другим играм", callback_data="show_games")],
    ])

    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
