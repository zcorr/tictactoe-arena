from fastapi import APIRouter, HTTPException, Header
from secrets import token_urlsafe

from app.schemas.game import (
    CreateGameResponse,
    JoinGameResponse,
    MoveRequest,
    MoveResponse,
    GameResponse,
)
from app.services.store import create_game, get_game, save_game


def check_winner(board: list[str]) -> str | None:
    winning_lines = [
        (0, 1, 2),
        (3, 4, 5),
        (6, 7, 8),
        (0, 3, 6),
        (1, 4, 7),
        (2, 5, 8),
        (0, 4, 8),
        (2, 4, 6),
    ]
    for a, b, c in winning_lines:
        if board[a] != "" and board[a] == board[b] == board[c]:
            return board[a]
    return None


router = APIRouter(prefix="/games", tags=["games"])


@router.post("", response_model=CreateGameResponse)
def api_create_game():
    game = create_game(player_x="player_x")
    return {"game": game, "player_token": game.player_x_token}


@router.get("/{game_id}", response_model=GameResponse)
def api_get_game(game_id: str):
    game = get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    return {"game": game}


@router.post("/{game_id}/join", response_model=JoinGameResponse)
def api_join_game(game_id: str):
    game = get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    if game.player_o is not None:
        raise HTTPException(status_code=400, detail="Game already has two players")

    game.player_o = "player_o"
    game.player_o_token = token_urlsafe(16)
    game.status = "in_progress"
    save_game(game)

    return {"game": game, "player_token": game.player_o_token}


@router.post("/{game_id}/move", response_model=MoveResponse)
def api_make_move(
    game_id: str,
    move: MoveRequest,
    x_player_token: str | None = Header(None, alias="X-Player-Token"),
    x_player_token_alt: str | None = Header(None, alias="x-player-token"),
):
    token = x_player_token or x_player_token_alt
    if not token:
        raise HTTPException(status_code=400, detail="Missing player token")

    game = get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    if game.status == "finished":
        raise HTTPException(status_code=400, detail="Game is already finished")

    if game.status != "in_progress":
        raise HTTPException(status_code=400, detail="Game is not in progress")

    if token == game.player_x_token:
        symbol = "X"
    elif token == game.player_o_token:
        symbol = "O"
    else:
        raise HTTPException(status_code=403, detail="Invalid player token")

    if symbol != game.turn:
        raise HTTPException(status_code=400, detail="Not your turn")

    pos = move.position
    if game.board[pos] != "":
        raise HTTPException(status_code=400, detail="Cell already taken")

    game.board[pos] = symbol

    winner = check_winner(game.board)
    if winner:
        game.status = "finished"
        game.winner = winner
    else:
        if "" not in game.board:
            game.status = "finished"
            game.winner = "draw"
        else:
            game.turn = "O" if game.turn == "X" else "X"

    save_game(game)
    return {"game": game}
