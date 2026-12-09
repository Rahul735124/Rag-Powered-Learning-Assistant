import { useState } from "react";
import { askQuestion } from "../api/client";
import type { ChatResponse } from "../api/types";

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  response?: ChatResponse;
}

interface Props {
  documentTitles: Record<string, string>;
}

export default function ChatPanel({ documentTitles }: Props) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [question, setQuestion] = useState("");
  const [asking, setAsking] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleAsk = async (event: React.FormEvent) => {
    event.preventDefault();
    const trimmed = question.trim();
    if (!trimmed || asking) return;

    setMessages((prev) => [...prev, { role: "user", content: trimmed }]);
    setQuestion("");
    setAsking(true);
    setError(null);

    try {
      const response = await askQuestion(trimmed);
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: response.answer, response },
      ]);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to get an answer.";
      setError(message);
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: `⚠ ${message}` },
      ]);
    } finally {
      setAsking(false);
    }
  };

  const titleFor = (documentId: string) =>
    documentTitles[documentId] ?? documentId.slice(0, 8) + "…";

  return (
    <section className="panel chat-panel">
      <h2>Ask Your Documents</h2>

      <div className="chat-history">
        {messages.length === 0 && (
          <p className="muted">Ask a question about your uploaded documents.</p>
        )}

        {messages.map((message, index) => (
          <div key={index} className={`chat-message ${message.role}`}>
            <div className="bubble">
              <p>{message.content}</p>

              {message.response && message.response.sources.length > 0 && (
                <div className="sources">
                  <span className="muted">Sources:</span>
                  {message.response.sources.map((source) => (
                    <span key={source.chunk_id} className="source-chip" title={`Score: ${source.score.toFixed(3)} · chunk ${source.chunk_index}`}>
                      {source.source}: {titleFor(source.document_id)}
                    </span>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}

        {asking && (
          <div className="chat-message assistant">
            <div className="bubble muted">Thinking…</div>
          </div>
        )}
      </div>

      {error && <p className="error">{error}</p>}

      <form onSubmit={handleAsk} className="chat-input-row">
        <input
          type="text"
          placeholder="Ask a question…"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          disabled={asking}
        />
        <button type="submit" disabled={asking || !question.trim()}>
          Ask
        </button>
      </form>
    </section>
  );
}
