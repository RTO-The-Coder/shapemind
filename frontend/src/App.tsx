import { useState } from "react";
import { useTranslation } from "react-i18next";
import { postChat } from "./api/chat";
import type { Turn } from "./chat/types";
import { ChatPanel } from "./components/ChatPanel";
import { Stage } from "./components/Stage";
import { TopBar } from "./components/TopBar";
import styles from "./App.module.css";
import type { Language } from "./i18n";

export default function App() {
  const { t: tran, i18n } = useTranslation();
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [turns, setTurns] = useState<Turn[]>([]);
  const [selected, setSelected] = useState(0); // which turn the stage shows
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");

  async function send(question: string) {
    setSending(true);
    setError("");
    try {
      const data = await postChat(
        question,
        conversationId,
        (i18n.resolvedLanguage ?? "en") as Language,
      );
      setConversationId(data.conversation_id);
      setTurns((previous) => [...previous, data.turn]);
      setSelected(turns.length); // the new turn is the last one
    } catch (error) {
      setError(tran("chat.apiError", { error: String(error) }));
    } finally {
      setSending(false);
    }
  }

  function newProblem() {
    setConversationId(null); // the next question starts a fresh conversation
    setTurns([]);
    setSelected(0);
    setError("");
  }

  const turn = turns[selected];

  return (
    <>
      <TopBar onNewProblem={newProblem} canReset={turns.length > 0} />
      <main className={styles.main}>
        <ChatPanel
          turns={turns}
          selected={selected}
          sending={sending}
          error={error}
          onSend={send}
          onSelect={setSelected}
        />
        {turn ? (
          <Stage turn={turn} />
        ) : (
          <div className={styles.empty}>{tran("stage.hint")}</div>
        )}
      </main>
    </>
  );
}
