# TicTacToe Arena

A small multiplayer Tic-Tac-Toe web app built to practice:

- Backend: Python, FastAPI (game API), Flask (stats service)
- Database: MongoDB
- Frontend: React + Redux (TypeScript)
- Tooling: Docker, Cursor

## Structure

- `backend/game_api` — FastAPI game server (rooms, moves, game state)
- `backend/stats_service` — Flask stats & leaderboard service
- `frontend/web` — React + Redux client
- `infra` — Docker Compose and infra config
