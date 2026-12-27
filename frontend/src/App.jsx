import { useState } from "react";
import "./App.css";
import ReactMarkdown from "react-markdown";

function App() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const sendMessage = async (e) => {
    e.preventDefault();

    if (!question.trim() || loading) return;

    const userQuestion = question.trim();

    setMessages((prev) => [
      ...prev,
      { role: "user", content: userQuestion },
    ]);

    setQuestion("");
    setLoading(true);

    try {
      const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const response = await fetch(`${API_URL}/api/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ question: userQuestion }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Something went wrong.");
      }

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.answer,
          sources: data.sources || [],
        },
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: `Sorry, I couldn't process your question. ${error.message}`,
          sources: [],
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="header">
        <div className="brand">
          <div className="brand-icon">F</div>
          <div>
            <h1>FinBase AI</h1>
            <p>Customer Support Assistant</p>
          </div>
        </div>
        <div className="status">
          <span className="status-dot"></span>
          AI Assistant
        </div>
      </header>

      <main className="main">
        <section className="welcome">
          <div className="welcome-icon">✦</div>
          <h2>Your Financial Questions, Answered.</h2>
          <p>
            Ask me anything about fixed deposits, savings accounts,
            credit cards, UPI, personal loans, and banking security.
          </p>
        </section>

        {messages.length === 0 && (
          <section className="suggestions">
            <button onClick={() => setQuestion("What additional interest rate do senior citizens get on fixed deposits?")}>
              Fixed deposit interest rates
            </button>
            <button onClick={() => setQuestion("How long does a UPI refund take?")}>
              UPI refund timelines
            </button>
            <button onClick={() => setQuestion("What documents are required for KYC?")}>
              KYC requirements
            </button>
            <button onClick={() => setQuestion("What are the eligibility criteria for a personal loan?")}>
              Personal loan eligibility
            </button>
          </section>
        )}

        <section className="chat">
          {messages.map((message, index) => (
            <div key={index} className={`message ${message.role}`}>
              <div className="message-label">
                {message.role === "user" ? "You" : "FinBase AI"}
              </div>
              <div className="message-content">
  <ReactMarkdown>
    {message.content.replace(/\\([*_])/g, "$1")}
  </ReactMarkdown>
</div>

              {message.sources?.length > 0 && (
                <div className="sources">
                  <strong>Sources</strong>
                  {message.sources.map((source, i) => (
                    <div className="source-item" key={i}>
                      {source.source} · Page {source.page}
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}

          {loading && (
            <div className="message assistant">
              <div className="message-label">FinBase AI</div>
              <div className="message-content loading">
                Thinking<span>.</span><span>.</span><span>.</span>
              </div>
            </div>
          )}
        </section>
      </main>

      <form className="input-area" onSubmit={sendMessage}>
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask your financial question..."
          disabled={loading}
        />
        <button type="submit" disabled={loading || !question.trim()}>
          Send ↗
        </button>
      </form>

      <footer>
        FinBase AI provides information based on available banking documents.
        Please verify important financial decisions with your bank.
      </footer>
    </div>
  );
}

export default App;