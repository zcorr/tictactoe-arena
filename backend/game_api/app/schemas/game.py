# app/schemas/game.py
from pydantic import BaseModel, Field
from typing import List, Literal, Optional
from datetime import datetime, timezone

Cell = Literal["", "X", "O"]
GameStatus = Literal["waiting", "in_progress", "finished"]
Winner = Optional[Literal["X", "O", "draw"]]

class Game(BaseModel):
    id: str

    board: List[Cell] = Field(default_factory=lambda: [""] * 9)
    status: GameStatus = Field(default="waiting")
    turn: Literal["X", "O"] = Field(default="X")

    player_x: Optional[str] = None
    player_o: Optional[str] = None

    winner: Winner = None

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    player_x_token: Optional[str] = None
    player_o_token: Optional[str] = None


class CreateGameResponse(BaseModel):
    game: Game
    player_token: str


class JoinGameResponse(BaseModel):
    game: Game
    player_token: str

class MoveRequest(BaseModel):
    position: int = Field(ge=0, le=8)
    # ge and le are for greater than or equal to and less than or equal to


class MoveResponse(BaseModel):
    game: Game

class GameResponse(BaseModel):
    game: Game
