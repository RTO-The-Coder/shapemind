import { useState } from "react";
import { postChat, type AgentRun } from "./api/chat";
import { ChatPanel } from "./components/ChatPanel";
import styles from "./App.module.css";

export default function App() {
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [runs, setRuns] = useState<AgentRun[]>([]);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");

  async function send(question: string) {
    setSending(true);
    setError("");
    try {
      const data = await postChat(question, conversationId);
      setConversationId(data.conversation_id);
      setRuns((previous) => [...previous, data.run]);
    } catch (error) {
      setError(`Could not reach the API: ${error}`);
    } finally {
      setSending(false);
    }
  }

  const latest = runs.at(-1);
  return (
    <div className={styles.page}>
      <ChatPanel runs={runs} sending={sending} error={error} onSend={send} />
      <pre className={styles.json}>
        {latest ? JSON.stringify(latest, null, 2) : ""}
      </pre>
    </div>
  );
}
