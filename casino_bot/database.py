"""
Database Module - SQLite3 with async support
Handles all persistence: Users, Balances, Games, Referrals, FSM States
"""

import aiosqlite
import logging
from datetime import datetime
from contextlib import asynccontextmanager
from config import Config, Roles

logger = logging.getLogger(__name__)


class Database:
    def __init__(self, db_path: str = Config.DB_PATH):
        self.db_path = db_path

    @asynccontextmanager
    async def get_connection(self):
        """Async context manager for database connections"""
        conn = await aiosqlite.connect(self.db_path)
        conn.row_factory = aiosqlite.Row
        await conn.execute("PRAGMA journal_mode=WAL;")  # Write-Ahead Logging for reliability
        await conn.execute("PRAGMA foreign_keys=ON;")
        try:
            yield conn
            await conn.commit()
        except Exception as e:
            await conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            await conn.close()

    async def init_db(self):
        """Initialize database schema"""
        async with self.get_connection() as conn:
            await conn.executescript("""
            -- Users table
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                last_name TEXT,
                role TEXT DEFAULT 'user',
                balance INTEGER DEFAULT 10000,
                total_bets INTEGER DEFAULT 0,
                total_wins INTEGER DEFAULT 0,
                total_losses INTEGER DEFAULT 0,
                games_played INTEGER DEFAULT 0,
                referrer_id INTEGER,
                referral_code TEXT UNIQUE,
                banned INTEGER DEFAULT 0,
                muted INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (referrer_id) REFERENCES users(user_id)
            );

            -- Game history table
            CREATE TABLE IF NOT EXISTS game_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                game_name TEXT NOT NULL,
                bet_amount INTEGER NOT NULL,
                win_amount INTEGER,
                is_win INTEGER,
                result_data TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            );

            -- FSM States (for preserving game state across restarts)
            CREATE TABLE IF NOT EXISTS fsm_states (
                user_id INTEGER PRIMARY KEY,
                state TEXT NOT NULL,
                data TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            );

            -- Admin actions log
            CREATE TABLE IF NOT EXISTS admin_actions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                admin_id INTEGER NOT NULL,
                action TEXT NOT NULL,
                target_user_id INTEGER,
                amount INTEGER,
                reason TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (admin_id) REFERENCES users(user_id),
                FOREIGN KEY (target_user_id) REFERENCES users(user_id)
            );

            -- Withdrawal requests
            CREATE TABLE IF NOT EXISTS withdrawals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount INTEGER NOT NULL,
                status TEXT DEFAULT 'pending',
                wallet_address TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                processed_at TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            );

            -- Fake wins log (for social engineering)
            CREATE TABLE IF NOT EXISTS fake_wins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                username TEXT NOT NULL,
                amount INTEGER NOT NULL,
                game_name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            -- Create indexes for performance
            CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);
            CREATE INDEX IF NOT EXISTS idx_game_history_user ON game_history(user_id);
            CREATE INDEX IF NOT EXISTS idx_game_history_date ON game_history(created_at);
            CREATE INDEX IF NOT EXISTS idx_withdrawals_status ON withdrawals(status);
            """)
            logger.info("Database initialized successfully")

    # ============== USER OPERATIONS ==============

    async def get_or_create_user(self, user_id: int, username: str = "", first_name: str = "") -> dict:
        """Get or create user"""
        async with self.get_connection() as conn:
            cursor = await conn.execute(
                "SELECT * FROM users WHERE user_id = ?",
                (user_id,)
            )
            user = await cursor.fetchone()

            if user:
                return dict(user)

            # Create new user
            import string
            import random
            referral_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

            await conn.execute("""
                INSERT INTO users (user_id, username, first_name, role, balance, referral_code)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (user_id, username, first_name, Roles.USER, Config.STARTING_BALANCE, referral_code))

            cursor = await conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
            return dict(await cursor.fetchone())

    async def get_user(self, user_id: int) -> dict or None:
        """Get user by ID"""
        async with self.get_connection() as conn:
            cursor = await conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
            user = await cursor.fetchone()
            return dict(user) if user else None

    async def update_balance(self, user_id: int, amount: int) -> bool:
        """Update user balance (amount can be negative)"""
        async with self.get_connection() as conn:
            cursor = await conn.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,))
            user = await cursor.fetchone()

            if not user:
                return False

            new_balance = dict(user)["balance"] + amount
            if new_balance < 0:
                return False

            await conn.execute(
                "UPDATE users SET balance = ?, updated_at = CURRENT_TIMESTAMP WHERE user_id = ?",
                (new_balance, user_id)
            )
            return True

    async def set_balance(self, user_id: int, amount: int) -> bool:
        """Force set balance (admin command)"""
        async with self.get_connection() as conn:
            await conn.execute(
                "UPDATE users SET balance = ?, updated_at = CURRENT_TIMESTAMP WHERE user_id = ?",
                (max(0, amount), user_id)
            )
            return True

    async def promote_user(self, user_id: int, role: str) -> bool:
        """Change user role"""
        if role not in Roles.HIERARCHY:
            return False

        async with self.get_connection() as conn:
            await conn.execute(
                "UPDATE users SET role = ?, updated_at = CURRENT_TIMESTAMP WHERE user_id = ?",
                (role, user_id)
            )
            return True

    # ============== GAME OPERATIONS ==============

    async def add_game_result(
        self,
        user_id: int,
        game_name: str,
        bet_amount: int,
        win_amount: int or None,
        is_win: bool,
        result_data: str = ""
    ) -> bool:
        """Log game result"""
        async with self.get_connection() as conn:
            await conn.execute("""
                INSERT INTO game_history (user_id, game_name, bet_amount, win_amount, is_win, result_data)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (user_id, game_name, bet_amount, win_amount, int(is_win), result_data))

            # Update user stats
            await conn.execute("""
                UPDATE users SET
                    total_bets = total_bets + 1,
                    total_wins = total_wins + ?,
                    games_played = games_played + 1,
                    updated_at = CURRENT_TIMESTAMP
                WHERE user_id = ?
            """, (int(is_win), user_id))

            return True

    async def get_user_stats(self, user_id: int) -> dict or None:
        """Get user game statistics"""
        async with self.get_connection() as conn:
            cursor = await conn.execute("""
                SELECT games_played, total_bets, total_wins, total_losses
                FROM users WHERE user_id = ?
            """, (user_id,))
            result = await cursor.fetchone()
            return dict(result) if result else None

    # ============== REFERRAL SYSTEM ==============

    async def get_referrals(self, user_id: int) -> list:
        """Get list of user's referrals"""
        async with self.get_connection() as conn:
            cursor = await conn.execute(
                "SELECT * FROM users WHERE referrer_id = ?",
                (user_id,)
            )
            referrals = await cursor.fetchall()
            return [dict(ref) for ref in referrals]

    async def add_referral(self, referrer_id: int, user_id: int) -> bool:
        """Add referral link"""
        async with self.get_connection() as conn:
            await conn.execute(
                "UPDATE users SET referrer_id = ? WHERE user_id = ?",
                (referrer_id, user_id)
            )
            return True

    # ============== FSM STATE PERSISTENCE ==============

    async def save_fsm_state(self, user_id: int, state: str, data: str = "") -> bool:
        """Save FSM state to database"""
        async with self.get_connection() as conn:
            await conn.execute("""
                INSERT OR REPLACE INTO fsm_states (user_id, state, data, updated_at)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            """, (user_id, state, data))
            return True

    async def get_fsm_state(self, user_id: int) -> dict or None:
        """Restore FSM state from database"""
        async with self.get_connection() as conn:
            cursor = await conn.execute(
                "SELECT state, data FROM fsm_states WHERE user_id = ?",
                (user_id,)
            )
            result = await cursor.fetchone()
            return dict(result) if result else None

    async def clear_fsm_state(self, user_id: int) -> bool:
        """Clear FSM state"""
        async with self.get_connection() as conn:
            await conn.execute("DELETE FROM fsm_states WHERE user_id = ?", (user_id,))
            return True

    # ============== ADMIN OPERATIONS ==============

    async def add_admin_action(
        self,
        admin_id: int,
        action: str,
        target_user_id: int or None = None,
        amount: int or None = None,
        reason: str = ""
    ) -> bool:
        """Log admin action"""
        async with self.get_connection() as conn:
            await conn.execute("""
                INSERT INTO admin_actions (admin_id, action, target_user_id, amount, reason)
                VALUES (?, ?, ?, ?, ?)
            """, (admin_id, action, target_user_id, amount, reason))
            return True

    async def ban_user(self, user_id: int) -> bool:
        """Ban user"""
        async with self.get_connection() as conn:
            await conn.execute("UPDATE users SET banned = 1 WHERE user_id = ?", (user_id,))
            return True

    async def unban_user(self, user_id: int) -> bool:
        """Unban user"""
        async with self.get_connection() as conn:
            await conn.execute("UPDATE users SET banned = 0 WHERE user_id = ?", (user_id,))
            return True

    async def mute_user(self, user_id: int) -> bool:
        """Mute user (disable commands)"""
        async with self.get_connection() as conn:
            await conn.execute("UPDATE users SET muted = 1 WHERE user_id = ?", (user_id,))
            return True

    async def unmute_user(self, user_id: int) -> bool:
        """Unmute user"""
        async with self.get_connection() as conn:
            await conn.execute("UPDATE users SET muted = 0 WHERE user_id = ?", (user_id,))
            return True

    # ============== WITHDRAWAL SYSTEM ==============

    async def create_withdrawal(self, user_id: int, amount: int, wallet: str = "") -> int or None:
        """Create withdrawal request"""
        async with self.get_connection() as conn:
            if not await self.update_balance(user_id, -amount):
                return None

            cursor = await conn.execute("""
                INSERT INTO withdrawals (user_id, amount, wallet_address)
                VALUES (?, ?, ?)
            """, (user_id, amount, wallet))
            return cursor.lastrowid

    async def get_pending_withdrawals(self) -> list:
        """Get all pending withdrawal requests"""
        async with self.get_connection() as conn:
            cursor = await conn.execute(
                "SELECT * FROM withdrawals WHERE status = 'pending'"
            )
            results = await cursor.fetchall()
            return [dict(row) for row in results]

    async def approve_withdrawal(self, withdrawal_id: int) -> bool:
        """Approve withdrawal"""
        async with self.get_connection() as conn:
            await conn.execute(
                "UPDATE withdrawals SET status = 'approved', processed_at = CURRENT_TIMESTAMP WHERE id = ?",
                (withdrawal_id,)
            )
            return True

    async def reject_withdrawal(self, withdrawal_id: int) -> bool:
        """Reject withdrawal and refund user"""
        async with self.get_connection() as conn:
            cursor = await conn.execute(
                "SELECT user_id, amount FROM withdrawals WHERE id = ?",
                (withdrawal_id,)
            )
            row = await cursor.fetchone()
            if not row:
                return False

            withdrawal = dict(row)
            await conn.execute(
                "UPDATE withdrawals SET status = 'rejected' WHERE id = ?",
                (withdrawal_id,)
            )
            await self.update_balance(withdrawal["user_id"], withdrawal["amount"])
            return True

    # ============== FAKE WINS ==============

    async def add_fake_win(self, username: str, amount: int, game_name: str) -> bool:
        """Log fake win for display"""
        async with self.get_connection() as conn:
            await conn.execute("""
                INSERT INTO fake_wins (username, amount, game_name)
                VALUES (?, ?, ?)
            """, (username, amount, game_name))
            return True

    async def get_recent_wins(self, limit: int = 10) -> list:
        """Get recent wins (real + fake)"""
        async with self.get_connection() as conn:
            cursor = await conn.execute("""
                SELECT * FROM fake_wins
                ORDER BY created_at DESC
                LIMIT ?
            """, (limit,))
            results = await cursor.fetchall()
            return [dict(row) for row in results]

    # ============== STATISTICS ==============

    async def get_players_count(self) -> int:
        """Get total players count"""
        async with self.get_connection() as conn:
            cursor = await conn.execute("SELECT COUNT(*) as count FROM users")
            result = await cursor.fetchone()
            return dict(result)["count"]

    async def get_total_balance(self) -> int:
        """Get total balance in system"""
        async with self.get_connection() as conn:
            cursor = await conn.execute("SELECT SUM(balance) as total FROM users")
            result = await cursor.fetchone()
            return dict(result)["total"] or 0

    async def get_leaderboard(self, limit: int = 10) -> list:
        """Get leaderboard by wins"""
        async with self.get_connection() as conn:
            cursor = await conn.execute("""
                SELECT user_id, username, total_wins, total_bets, balance
                FROM users
                ORDER BY total_wins DESC
                LIMIT ?
            """, (limit,))
            results = await cursor.fetchall()
            return [dict(row) for row in results]


# Global database instance
db = Database()
