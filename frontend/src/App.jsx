import { useState } from "react";
import { askQuestion } from "./services/api";
import QueryBox from "./components/QueryBox";
import AnswerCard from "./components/AnswerCard";
import Sources from "./components/Sources";

import "./styles/app.css";

function App() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [sources, setSources] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleAsk = async () => {
    if (!question.trim()) return;

    try {
      setLoading(true);
      setError("");
      setAnswer("");
      setSources([]);

      const data = await askQuestion(question);
      setAnswer(data.answer);
      setSources(data.sources);
    } catch (err) {
      setError("Failed to get response from server.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      <h1> 🚨 Disaster Management AI Assistant</h1>
      <p style={{ color: "#9ca3af", marginBottom: "25px"}}>Ask safety questions based on official government guidelines </p>
      <QueryBox
        question={question}
        setQuestion={setQuestion}
        onAsk={handleAsk}
      />

      {loading && <p className="loading">Thinking...</p>}

      {error && <p className="error">{error}</p>}

      {answer && <AnswerCard answer={answer} />}

      <Sources sources={sources} />
    </div>
  );

}

export default App;