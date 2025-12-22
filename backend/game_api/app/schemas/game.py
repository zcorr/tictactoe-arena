from pydantic import BaseModel, Field
from typing import List, Literal, Optional
from datetime import datetime, timezone


Cell = Literal["", "X", "O"]
GameStatus = Literal["waiting", "in_progress", "finished"]
Winner = Optional[Literal["X", "O", "draw"]]

class Game(BaseModel):
    id: str = Field(..., description="Unique game ID")

    board: List[Cell] = Field(default_factory = lambda: [""]*9)
    status: GameStatus = Field(default="waiting")
    turn: Literal["X", "O"] = Field(default="X")

    player_x: Optional[str] = Field(default=None, description="Player ID for X")
    # This can just as easily be Optional[str] = None because that defaults as an optional but the description is still useful
    player_o: Optional[str] = Field(default=None, description="Player ID for O")

    winner: Winner = Field(default=None)

    created_at: datetime = Field(default_factory=datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=datetime.now(timezone.utc))


class CreateGameResponse(BaseModel):
    game: Game


class JoinGameResponse(BaseModel):
    game: Game


class MoveRequest(BaseModel):
    position: int = Field(ge=0, le=8)
    # ge and le are for greater than or equal to and less than or equal to


class MoveResponse(BaseModel):
    game: Game