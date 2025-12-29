from fastapi import FastAPI
from app.routers.games import router as games_router
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(title="TicTacToe Arena - Game API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(games_router)


@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/")
def root():
    return {"message": "Game API is running. See /docs"}

