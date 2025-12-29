import { useEffect, useState } from "react";

type Cell = "" | "X" | "O";

type Game = {
  id: string;
  board: Cell[];
  status: "waiting" | "in_progress" | "finished";
  turn: "X" | "O";
  winner: "X" | "O" | "draw" | null;
};

const API_BASE = "http://localhost:8000";

const tokenKey = (gameId: string) => `ttt:${gameId}:token`;
const roleKey = (gameId: string) => `ttt:${gameId}:role`; // "X" | "O"



export default function App() {
  const [game, setGame] = useState<Game | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [gameIdInput, setGameIdInput] = useState("");
  const [playerToken, setPlayerToken] = useState<string | null>(null);
  const [playerRole, setPlayerRole] = useState<"X" | "O" | null>(null);
  const fetchGame = async (gameId: string) => {
    try {
      const res = await fetch(`${API_BASE}/games/${gameId}`);
      const data = await res.json();

      if (!res.ok) {
        setError(data.detail ?? "Failed to fetch game");
        return;
      }

      setGame(data.game);

      const savedToken = sessionStorage.getItem(tokenKey(gameId));
      if (savedToken) {
        setPlayerToken(savedToken);
      } else {
        setPlayerToken(null);
      }

      const savedRole = sessionStorage.getItem(roleKey(gameId)) as "X" | "O" | null;
      if (savedRole === "X" || savedRole === "O") {
        setPlayerRole(savedRole);
      } else {
        setPlayerRole(null);
      }
    } catch (e) {
      setError(String(e));
    }
  };

  const loadGame = async () => {
    const id = gameIdInput.trim();
    if (!id) return;
    setError(null);
    await fetchGame(id);
  };

  const createGame = async () => {
    try {
      setError(null);
      const res = await fetch(`${API_BASE}/games`, { method: "POST" });
      const data = await res.json();

      if (!res.ok) {
        setError(data.detail ?? "Create failed");
        return;
      }

      setPlayerToken(data.player_token);
      setPlayerRole("X");
      sessionStorage.setItem(tokenKey(data.game.id), data.player_token);
      sessionStorage.setItem(roleKey(data.game.id), "X");
      setGame(data.game);
      setGameIdInput(data.game.id); // nice: auto-fill so you can copy it
    } catch (e) {
      setError(String(e));
    }
  };

  const joinGame = async () => {
    if (!game) return;
    try {
      setError(null);
      const res = await fetch(`${API_BASE}/games/${game.id}/join`, { method: "POST" });
      const data = await res.json();

      if (!res.ok) {
        setError(data.detail ?? "Join failed");
        return;
      }
      setPlayerToken(data.player_token);
      setPlayerRole("O");
      sessionStorage.setItem(tokenKey(data.game.id), data.player_token);
      sessionStorage.setItem(roleKey(data.game.id), "O");

      setGame(data.game);
    } catch (e) {
      setError(String(e));
    }
  };

  const makeMove = async (pos: number) => {
    if (!game) return;
  
    if (!playerToken) {
      setError("Join the game before making moves");
      return;
    }
  
    try {
      setError(null);
      const res = await fetch(`${API_BASE}/games/${game.id}/move`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          // Send a single player token header; some browsers (like Safari)
          // will merge duplicate headers into a comma-separated list, which
          // breaks backend token matching.
          "X-Player-Token": playerToken,
        },
        body: JSON.stringify({ position: pos }),
      });
      const data = await res.json();
  
      if (!res.ok) {
        setError(data.detail ?? "Move failed");
        return;
      }
  
      setGame(data.game);
    } catch (e) {
      setError(String(e));
    }
  };
  

  // Polling: keep this tab synced with server state
  useEffect(() => {
    if (!game?.id) return;

    const interval = setInterval(() => {
      fetchGame(game.id);
    }, 1000);

    return () => clearInterval(interval);
  }, [game?.id]);

  return (
    <div style={{ padding: 24, fontFamily: "system-ui, sans-serif" }}>
      <h1>TicTacToe Arena</h1>

      <div style={{ display: "flex", gap: 8, marginBottom: 12 }}>
        <input
          value={gameIdInput}
          onChange={(e) => setGameIdInput(e.target.value)}
          placeholder="Paste game id…"
          style={{ padding: 8, width: 320 }}
        />
        <button onClick={loadGame}>Load Game</button>
      </div>

      <div style={{ display: "flex", gap: 12, marginBottom: 16 }}>
        <button onClick={createGame}>Create Game</button>
        <button onClick={joinGame} disabled={!game || game.status !== "waiting" || !!playerToken}>
          Join Game
        </button>
        {game && playerToken && (
          <button
            onClick={() => {
              sessionStorage.removeItem(tokenKey(game.id));
              sessionStorage.removeItem(roleKey(game.id));
              setPlayerToken(null);
              setPlayerRole(null);
            }}
          >
            Leave / Clear Identity
          </button>
        )}
      </div>

      {error && <p style={{ color: "crimson" }}>{error}</p>}

      {!game && <p>Create a game to begin.</p>}

      {game && (
        <>
          <p>
            <b>Game ID:</b> {game.id}
          </p>
          <p>
            <b>Status:</b> {game.status} &nbsp; | &nbsp; <b>Turn:</b> {game.turn}
          </p>
          <p>
            <b>You are:</b>{" "}
            {playerRole === "X" || playerRole === "O" ? playerRole : "not joined"}
          </p>
          {game.status === "waiting" && (
            <p>Waiting for opponent to join…</p>
          )}
          {game.winner && (
            <p>
              <b>Winner:</b> {game.winner}
            </p>
          )}

          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(3, 90px)",
              gap: 10,
              marginTop: 18,
            }}
          >
            {game.board.map((cell, i) => (
              <button
                key={i}
                onClick={() => makeMove(i)}
                style={{
                  width: 90,
                  height: 90,
                  fontSize: 36,
                  cursor: "pointer",
                }}
              >
                {cell}
              </button>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
