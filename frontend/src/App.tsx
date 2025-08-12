import React, { useState, useEffect } from 'react';
import { Chessboard } from 'react-chessboard';
import './App.css';

function App() {
  const [gamePosition, setGamePosition] = useState("start");
  const [gameStatus, setGameStatus] = useState("Game in progress...");

  useEffect(() => {
    const socket = new WebSocket("ws://localhost:8000/ws");

    socket.onopen = () => {
      console.log("WebSocket connection established");
    };

    socket.onmessage = (event) => {
      const message = event.data;
      if (message.startsWith("Game over:")) {
        setGameStatus(message);
      } else {
        setGamePosition(message);
      }
    };

    socket.onclose = () => {
      console.log("WebSocket connection closed");
      setGameStatus("Connection lost. Please refresh.");
    };

    // Cleanup the WebSocket connection when the component unmounts
    return () => {
      socket.close();
    };
  }, []); // The empty dependency array ensures this effect runs only once

  const handleNewGame = () => {
    window.location.reload();
  };

  return (
    <div className="App">
      <h1>AI Chess Arena</h1>
      <div className="board-container">
        <Chessboard position={gamePosition} />
      </div>
      <p className="status">{gameStatus}</p>
      <button onClick={handleNewGame} className="new-game-btn">
        New Game
      </button>
    </div>
  );
}

export default App;
