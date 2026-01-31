"""
Handlers __init__ - Load all routers
"""

from .start import router as start_router
from .games_menu import router as games_menu_router
from .games_play import router as games_play_router
from .admin import router as admin_router

__all__ = [
    "start_router",
    "games_menu_router",
    "games_play_router",
    "admin_router",
]
