from fastapi import APIRouter, HTTPException
from app.schemas.game import (
    CreateGameResponse,
    JoinGameResponse,
    MoveRequest,
    MoveResponse,
)
from app.services.store import create_game, get_game, save_game

# This is a helper function to check for a winner, it checks all possible winning lines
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


    
# Router for games
router = APIRouter(
    prefix="/games",
    tags=["games"],
)

# Create a game
@router.post("", response_model=CreateGameResponse)
def api_create_game():
    game = create_game(player_x="player_x")
    return {"game": game}

# Get a game
@router.get("/{game_id}", response_model=CreateGameResponse)
def api_get_game(game_id: str):
    game = get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    return {"game": game}

# Join a game
@router.post("/{game_id}/join", response_model=JoinGameResponse)
def api_join_game(game_id: str):
    game = get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    if game.player_o is not None:
        raise HTTPException(status_code=400, detail="Game already has two players")

    game.player_o = "player_o"
    game.status = "in_progress"
    save_game(game)

    return {"game": game}

# Make a move
@router.post("/{game_id}/move", response_model=MoveResponse)
def api_make_move(game_id: str, move: MoveRequest):

    
    game = get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    # If the game is finished, raise an error
    if game.status == "finished":
        raise HTTPException(status_code=400, detail="Game is already finished")

    # Must be in progress
        raise HTTPException(status_code=400, detail="Game is not in progress")

    pos = move.position

    # Cell must be empty
    if game.board[pos] != "":
        raise HTTPException(status_code=400, detail="Cell already taken")

    # Apply move using the current turn ("X" or "O")
    game.board[pos] = game.turn


    # Check for winner
    winner = check_winner(game.board)
    if winner:
        game.status = "finished"
        game.winner = winner
    else:
        # Check for draw (no empty cells left)
        if "" not in game.board:
            game.status = "finished"
            game.winner = "draw"
        else:
            # Switch turns only if game continues
            game.turn = "O" if game.turn == "X" else "X"

    save_game(game)
    return {"game": game}