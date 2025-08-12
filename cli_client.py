import asyncio
import websockets
import json
import chess
import os

def clear_console():
    """Clears the console screen."""
    os.system('cls' if os.name == 'nt' else 'clear')

async def main():
    """Connects to the chess server and displays the game."""
    uri = "ws://localhost:8000/ws"
    board = chess.Board()  # Initialize the board to handle scope correctly
    try:
        async with websockets.connect(uri) as websocket:
            print("Connected to AI Chess Arena. Game is starting...")
            await asyncio.sleep(1)

            async for message in websocket:
                data = json.loads(message)
                clear_console()

                print("--- AI Chess Arena ---")

                if "fen" in data:
                    # Update the board with the new state from the server
                    board = chess.Board(data["fen"])
                    print(board)
                    print("\n--- Move History ---")
                    print(data.get("pgn", ""))

                if "status" in data:
                    print(f"\n--- Game Status ---")
                    print(data["status"])

                if board.is_game_over():
                    print("\nGame has concluded. Closing connection.")
                    break

    except (websockets.exceptions.ConnectionClosedError, ConnectionRefusedError):
        print("Connection to the server failed. Is the backend running?")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nClient stopped by user.")
