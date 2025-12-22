from fastapi import APIRouter, HTTPException

from app.schemas.game import CreateGameResponse
from app.services.store import create_game, get_game


# Router for games
router = APIRouter(
    prefix="/games",
    tags=["games"],
)


@router.post("", response_model=CreateGameResponse)
def api_create_game():
    game = create_game(player_x="player_x")
    return {"game": game}

@router.get("/{game_id}", response_model=CreateGameResponse)
def api_get_game(game_id: str):
    game = get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    return {"game": game}

