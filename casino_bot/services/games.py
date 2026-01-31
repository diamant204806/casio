"""
Games Service - Game logic for Dice, Slots, Mines
"""

import random
import json
import logging
from dataclasses import dataclass
from typing import Tuple, List

logger = logging.getLogger(__name__)


@dataclass
class GameResult:
    """Result of a game"""
    is_win: bool
    win_amount: int
    message: str
    data: str  # JSON data for logging


class DiceGame:
    """
    Classic Dice Game (Cube)
    User bets -> Bot rolls dice (1-6)
    User predicts 1-3 (low) or 4-6 (high)
    Win x2 payout
    """

    MIN_ROLL = 1
    MAX_ROLL = 6
    WIN_MULTIPLIER = 2

    @staticmethod
    def play(bet_amount: int, prediction: str) -> GameResult:
        """
        Args:
            bet_amount: Amount to bet (in cents)
            prediction: "low" (1-3) or "high" (4-6)
        """
        roll = random.randint(DiceGame.MIN_ROLL, DiceGame.MAX_ROLL)
        is_low = roll <= 3

        is_win = (prediction.lower() == "low" and is_low) or (prediction.lower() == "high" and not is_low)

        win_amount = bet_amount * DiceGame.WIN_MULTIPLIER if is_win else 0

        roll_emoji = "🎲"
        prediction_text = "LOW (1-3)" if prediction.lower() == "low" else "HIGH (4-6)"

        message = f"""
{roll_emoji} <b>DICE GAME</b>

🎯 Ваше предсказание: <b>{prediction_text}</b>
🔢 Выпало: <b>{roll}</b>

{'✅ <b>ВЫИГРЫШ!</b>' if is_win else '❌ <b>ПРОИГРЫШ</b>'}
💰 Выигрыш: ${win_amount / 100:.2f}
        """.strip()

        data = json.dumps({"game": "dice", "roll": roll, "prediction": prediction, "is_win": is_win})

        return GameResult(
            is_win=is_win,
            win_amount=win_amount,
            message=message,
            data=data
        )


class SlotsGame:
    """
    Slots Game (777)
    3 reels with symbols: 🍒 🍋 🍊 🎰 7️⃣
    Jackpot (7 7 7): x10 payout
    Two matches (7 7 X): x3 payout
    """

    SYMBOLS = ["🍒", "🍋", "🍊", "🎰", "7️⃣"]
    WIN_MULTIPLIER_TWO = 3
    WIN_MULTIPLIER_THREE = 10
    WIN_MULTIPLIER_JACKPOT = 20  # All 7s

    @staticmethod
    def play(bet_amount: int) -> GameResult:
        """Spin the slots"""
        reels = [random.choice(SlotsGame.SYMBOLS) for _ in range(3)]

        is_jackpot = all(reel == "7️⃣" for reel in reels)
        is_all_same = reels[0] == reels[1] == reels[2] and not is_jackpot
        is_two_match = reels[0] == reels[1] or reels[1] == reels[2] or reels[0] == reels[2]

        if is_jackpot:
            win_amount = bet_amount * SlotsGame.WIN_MULTIPLIER_JACKPOT
            multiplier_text = f"x{SlotsGame.WIN_MULTIPLIER_JACKPOT} JACKPOT!!!"
        elif is_all_same:
            win_amount = bet_amount * SlotsGame.WIN_MULTIPLIER_THREE
            multiplier_text = f"x{SlotsGame.WIN_MULTIPLIER_THREE}"
        elif is_two_match:
            win_amount = bet_amount * SlotsGame.WIN_MULTIPLIER_TWO
            multiplier_text = f"x{SlotsGame.WIN_MULTIPLIER_TWO}"
        else:
            win_amount = 0
            multiplier_text = "LOSE"

        is_win = win_amount > 0

        message = f"""
🎰 <b>SLOTS GAME</b>

{'=' * 30}
{reels[0]} | {reels[1]} | {reels[2]}
{'=' * 30}

{'🎉 <b>JACKPOT!</b> 7️⃣ 7️⃣ 7️⃣' if is_jackpot else ('✅ <b>ВЫИГРЫШ!</b>' if is_win else '❌ <b>ПРОИГРЫШ</b>')}

💰 Выигрыш: ${win_amount / 100:.2f} ({multiplier_text})
        """.strip()

        data = json.dumps({
            "game": "slots",
            "reels": reels,
            "is_win": is_win,
            "multiplier": multiplier_text
        })

        return GameResult(
            is_win=is_win,
            win_amount=win_amount,
            message=message,
            data=data
        )


class MinesGame:
    """
    Minesweeper Game
    Grid 3x3 with hidden mines and treasures
    User clicks cells, reveal treasure (+) or mine (-)
    Can cash out at any time
    """

    GRID_SIZE = 3
    TOTAL_CELLS = GRID_SIZE * GRID_SIZE
    MINE_COUNT = 3
    BASE_MULTIPLIER = 1.5

    @staticmethod
    def generate_game_state() -> dict:
        """Generate initial game state"""
        all_cells = list(range(MinesGame.TOTAL_CELLS))
        mine_positions = set(random.sample(all_cells, MinesGame.MINE_COUNT))

        grid = []
        for i in range(MinesGame.TOTAL_CELLS):
            is_mine = i in mine_positions
            grid.append({"revealed": False, "is_mine": is_mine})

        return {
            "grid": grid,
            "revealed_count": 0,
            "safe_clicks": 0,
            "current_multiplier": MinesGame.BASE_MULTIPLIER
        }

    @staticmethod
    def render_grid(game_state: dict, show_all: bool = False) -> str:
        """Render game grid"""
        grid = game_state["grid"]
        emoji_grid = []

        for i, cell in enumerate(grid):
            if not cell["revealed"] and not show_all:
                emoji_grid.append("❓")
            elif cell["is_mine"]:
                emoji_grid.append("💣")
            else:
                emoji_grid.append("💎")

            if (i + 1) % MinesGame.GRID_SIZE == 0:
                emoji_grid.append("\n")

        return "".join(emoji_grid)

    @staticmethod
    def click_cell(game_state: dict, cell_index: int) -> Tuple[bool, dict]:
        """
        Click a cell
        Returns: (is_mine_hit, updated_game_state)
        """
        if not (0 <= cell_index < MinesGame.TOTAL_CELLS):
            return False, game_state

        cell = game_state["grid"][cell_index]
        if cell["revealed"]:
            return False, game_state

        cell["revealed"] = True
        is_mine = cell["is_mine"]

        if not is_mine:
            game_state["safe_clicks"] += 1
            game_state["current_multiplier"] += 0.5

        return is_mine, game_state

    @staticmethod
    def play_turn(game_state: dict, cell_index: int, bet_amount: int) -> GameResult:
        """Process one turn"""
        is_mine, updated_state = MinesGame.click_cell(game_state, cell_index)

        if is_mine:
            # Hit a mine - lose bet
            message = f"""
💣 <b>MINES GAME</b>

{MinesGame.render_grid(updated_state, show_all=True)}

❌ <b>ПРОИГРЫШ!</b> Вы нажали на бомбу!

💸 Потеря: ${bet_amount / 100:.2f}
            """.strip()

            return GameResult(
                is_win=False,
                win_amount=0,
                message=message,
                data=json.dumps({"game": "mines", "result": "mine_hit"})
            )
        else:
            # Safe click
            current_win = int(bet_amount * updated_state["current_multiplier"])

            message = f"""
💎 <b>MINES GAME</b>

{MinesGame.render_grid(updated_state)}

✅ <b>БЕЗОПАСНО!</b>
Текущий выигрыш: ${current_win / 100:.2f} (x{updated_state["current_multiplier"]:.1f})

Нажимайте еще или кешируйте выигрыш!
            """.strip()

            return GameResult(
                is_win=False,  # Not final win yet
                win_amount=0,  # Profit saved to DB later
                message=message,
                data=json.dumps({
                    "game": "mines",
                    "result": "safe_click",
                    "multiplier": updated_state["current_multiplier"],
                    "potential_win": current_win
                })
            )


class RouletteGame:
    """
    Roulette Game
    Spin the wheel: Red/Black/Green(0)
    """

    RED_NUMBERS = [1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36]
    BLACK_NUMBERS = [2, 4, 6, 8, 10, 11, 13, 15, 17, 20, 22, 24, 26, 28, 29, 31, 33, 35]
    PAYOUT_RED_BLACK = 2
    PAYOUT_ZERO = 36  # Rare win

    @staticmethod
    def play(bet_amount: int, color: str) -> GameResult:
        """
        Args:
            bet_amount: Amount to bet
            color: "red", "black", or "zero"
        """
        spin = random.randint(0, 36)

        if spin == 0:
            is_win = color.lower() == "zero"
            multiplier = RouletteGame.PAYOUT_ZERO if is_win else 1
        elif spin in RouletteGame.RED_NUMBERS:
            is_win = color.lower() == "red"
            multiplier = RouletteGame.PAYOUT_RED_BLACK if is_win else 1
        else:
            is_win = color.lower() == "black"
            multiplier = RouletteGame.PAYOUT_RED_BLACK if is_win else 1

        win_amount = bet_amount * multiplier if is_win else 0

        color_text = "🔴 RED" if spin in RouletteGame.RED_NUMBERS else ("⚫ BLACK" if spin else "🟢 ZERO")

        message = f"""
🎡 <b>ROULETTE GAME</b>

🎯 Ваша ставка: <b>{color.upper()}</b>
🔢 Выпало: <b>{color_text}</b>

{'✅ <b>ВЫИГРЫШ!</b>' if is_win else '❌ <b>ПРОИГРЫШ</b>'}
💰 Выигрыш: ${win_amount / 100:.2f}
        """.strip()

        return GameResult(
            is_win=is_win,
            win_amount=win_amount,
            message=message,
            data=json.dumps({"game": "roulette", "spin": spin, "color": color, "is_win": is_win})
        )


class BlackjackGame:
    """
    Simplified Blackjack
    User vs Dealer
    """

    @staticmethod
    def get_card_value(card: str) -> int:
        """Get card value"""
        if card in ["J", "Q", "K"]:
            return 10
        elif card == "A":
            return 11
        else:
            return int(card)

    @staticmethod
    def play(bet_amount: int, user_cards: List[str], dealer_visible: str) -> GameResult:
        """Simplified blackjack turn"""
        deck = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"] * 4

        user_hand_value = sum(BlackjackGame.get_card_value(card) for card in user_cards)
        
        # Simplified: if user hits 17+, wins
        is_win = 17 <= user_hand_value <= 21

        win_amount = bet_amount * 2 if is_win else 0

        message = f"""
🃏 <b>BLACKJACK</b>

💳 Ваши карты: {' '.join(user_cards)} = <b>{user_hand_value}</b>
💳 Карта дилера: <b>{dealer_visible}</b>

{'✅ <b>ВЫИГРЫШ!</b>' if is_win else '❌ <b>ПРОИГРЫШ</b>'}
💰 Выигрыш: ${win_amount / 100:.2f}
        """.strip()

        return GameResult(
            is_win=is_win,
            win_amount=win_amount,
            message=message,
            data=json.dumps({"game": "blackjack", "cards": user_cards, "is_win": is_win})
        )
