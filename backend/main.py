import asyncio
import chess
import chess.engine
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
import random
import json

app = FastAPI()

# --- AI Implementation ---

# Simple piece values
piece_values = {
    chess.PAWN: 1,
    chess.KNIGHT: 3,
    chess.BISHOP: 3,
    chess.ROOK: 5,
    chess.QUEEN: 9,
    chess.KING: 0
}

# Basic evaluation function
def evaluate_board(board: chess.Board):
    if board.is_checkmate():
        if board.turn: return -9999  # Black wins
        else: return 9999  # White wins
    if board.is_stalemate() or board.is_insufficient_material():
        return 0

    score = 0
    for piece_type in piece_values:
        score += len(board.pieces(piece_type, chess.WHITE)) * piece_values[piece_type]
        score -= len(board.pieces(piece_type, chess.BLACK)) * piece_values[piece_type]
    return score

class MinimaxAI:
    """An AI that uses the minimax algorithm with alpha-beta pruning."""
    def __init__(self, depth=3):
        self.depth = depth

    def get_move(self, board: chess.Board):
        return self.minimax_root(board, self.depth)

    def minimax_root(self, board: chess.Board, depth: int):
        best_move = None
        max_eval = -float('inf')
        for move in board.legal_moves:
            board.push(move)
            eval = self.minimax(board, depth - 1, -float('inf'), float('inf'), False)
            board.pop()
            if eval > max_eval:
                max_eval = eval
                best_move = move
        return best_move

    def minimax(self, board: chess.Board, depth: int, alpha: float, beta: float, maximizing_player: bool):
        if depth == 0 or board.is_game_over():
            return evaluate_board(board)

        if maximizing_player:
            max_eval = -float('inf')
            for move in board.legal_moves:
                board.push(move)
                eval = self.minimax(board, depth - 1, alpha, beta, False)
                board.pop()
                max_eval = max(max_eval, eval)
                alpha = max(alpha, eval)
                if beta <= alpha:
                    break
            return max_eval
        else:
            min_eval = float('inf')
            for move in board.legal_moves:
                board.push(move)
                eval = self.minimax(board, depth - 1, alpha, beta, True)
                board.pop()
                min_eval = min(min_eval, eval)
                beta = min(beta, eval)
                if beta <= alpha:
                    break
            return min_eval

class RandomAI:
    """A simple AI that picks a random legal move."""
    def get_move(self, board: chess.Board):
        legal_moves = list(board.legal_moves)
        return random.choice(legal_moves) if legal_moves else None


# --- WebSocket Game Loop ---

async def game_loop(websocket: WebSocket):
    """Manages a single chess game between two AIs."""
    board = chess.Board()
    # Let's pit the Minimax AI against the Random AI
    ai_white = MinimaxAI(depth=3)
    ai_black = RandomAI()

    players = {
        chess.WHITE: ai_white,
        chess.BLACK: ai_black
    }

    move_history = []

    await websocket.accept()

    try:
        # Send initial state
        await websocket.send_text(json.dumps({
            "fen": board.fen(),
            "pgn": chess.Board().variation_san(board.move_stack)
        }))

        while not board.is_game_over():
            player = players[board.turn]
            move = player.get_move(board)

            if move:
                san_move = board.san(move)
                board.push(move)
                move_history.append(san_move)

                # Send the updated state to the client
                await websocket.send_text(json.dumps({
                    "fen": board.fen(),
                    "pgn": " ".join(f"{i//2 + 1}. {m}" for i, m in enumerate(move_history) if i % 2 == 0)
                }))
                await asyncio.sleep(0.5) # Pause to make it watchable
            else:
                break

        result = board.result()
        await websocket.send_text(json.dumps({"status": f"Game over: {result}"}))

    except WebSocketDisconnect:
        print("Client disconnected")
    except Exception as e:
        print(f"An error occurred: {e}")
        await websocket.close(code=1011, reason=str(e))


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await game_loop(websocket)
