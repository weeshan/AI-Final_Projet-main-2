# Runs your real Python AI for the Connect 4 UI
# Put this file and connect4_backend.html in the same folder as search.py, load_game.py etc.
#   pip install flask
#   python server.py   then open http://127.0.0.1:5001

from flask import Flask, request, jsonify, send_from_directory

from load_game import load_engine
from search import SearchEngine

Connect4 = load_engine()["Connect4"]
app = Flask(__name__)



@app.get("/")
def index():
    return send_from_directory(".", "connect4_backend.html")


# The page sends board[row][col] (row 0 = top, 0/1/2) and whose turn it is
@app.post("/api/move")
def move():
    data = request.get_json()
    config = data.get("config", {})
    if not isinstance(config, dict):
        return jsonify(error="Invalid AI settings"), 400
    depth = config.get("depth", 8)
    heuristic = config.get("heuristic", "B")
    alpha_beta = config.get("alpha_beta", True)
    adaptive = config.get("adaptive", True)

    if (type(depth) is not int or not 1 <= depth <= 8
            or heuristic not in ("A", "B")
            or type(alpha_beta) is not bool
            or type(adaptive) is not bool):
        return jsonify(error="Invalid AI settings"), 400

    adaptive = adaptive and alpha_beta
    g = Connect4()
    g.board = data["board"]
    g.current = data["player"]
    g.moves_played = sum(cell != 0 for row in g.board for cell in row)

    # Preserve the original AI defaults, but allow fixed-depth comparisons.
    engine = SearchEngine(
        depth=depth,
        heuristic=heuristic,
        alpha_beta=alpha_beta,
        endgame=16 if adaptive else 0,
        time_limit=1.0 if adaptive else None,
    )
    col = engine.choose_move(g)
    stats = engine.stats
    applied = dict(depth=engine.depth, heuristic=heuristic,
                   alpha_beta=engine.alpha_beta, adaptive=adaptive)

    print(
        f"\n[AI] Depth={engine.depth} | Alpha-Beta={engine.alpha_beta} | "
        f"Heuristic={heuristic} | Adaptive={adaptive}\n"
        f"[AI] Completed depth={stats['depth']} | Nodes={stats['nodes']} | "
        f"Pruned={stats['pruned_branches']} | Score={stats['score']} | "
        f"Time={stats['time_s']:.4f}s | Column={col + 1}",
        flush=True,
    )
    return jsonify(col=col, config=applied, stats=stats)


if __name__ == "__main__":
    app.run(port=5001)
