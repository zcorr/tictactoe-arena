# Temp database before we get to MongoDB
from typing import Dict, Optional
from uuid import uuid4
from datetime import datetime, timezone
from app.schemas.game import Game
from secrets import token_urlsafe

GAMES: Dict[str, Game] = {}

def create_game(player_x: Optional[str] = None) -> Game:
    game_id = str(uuid4())
    now = datetime.now(timezone.utc)

    x_token = token_urlsafe(16)

    game = Game(
        id=game_id,
        player_x=player_x,
        player_x_token=x_token,
        created_at=now,
        updated_at=now,
    )

    GAMES[game_id] = game
    return game

def get_game(game_id: str) -> Optional[Game]:
    return GAMES.get(game_id)

def save_game(game: Game) -> None:
    game.updated_at = datetime.now(timezone.utc)
    GAMES[game.id] = game
