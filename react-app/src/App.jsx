import { useState, useEffect } from "react";
import "./App.css";

function App() {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const analyzeFrequency = async () => {
    setLoading(true);
    setResult(null);

    try {
      const response = await fetch("http://127.0.0.1:5000/analyze-frequency");
      const data = await response.json();
      setResult(data);
    } catch (error) {
      console.error(error);
      setResult({ error: "Failed to connect with backend" });
    }

    setLoading(false);
  };

  const [stars, setStars] = useState([]);

  useEffect(() => {
    const newStars = Array.from({ length: 100 }).map(() => ({
      top: Math.random() * 100,
      left: Math.random() * 100,
      size: Math.random() * 2 + 1,
      delay: Math.random() * 3,
    }));
    setStars(newStars);
  }, []);

  return (
    <div className="app-container">
      <div className="stars">
        {stars.map((star, i) => (
          <span
            key={i}
            className="star"
            style={{
              top: `${star.top}%`,
              left: `${star.left}%`,
              width: `${star.size}px`,
              height: `${star.size}px`,
              animationDelay: `${star.delay}s`,
            }}
          />
        ))}
      </div>

      <div className="card">
        <h1>Tuner</h1>
        <button className="button" onClick={analyzeFrequency}>
          Analyze Frequency
        </button>

        {loading && <p className="loading">Analyzing...</p>}
        {result && result.error && <p className="error">{result.error}</p>}
        {result && !result.error && (
          <div className="result">
            <p><strong>Frequency:</strong> {result.frequency.toFixed(2)} Hz</p>
            <p><strong>Note:</strong> {result.note}{result.octave}</p>
            <p><strong>Cents deviation:</strong> {result.cents.toFixed(2)}</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
